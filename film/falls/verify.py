"""CPU-only check of trajectory units and deterministic random-access updates."""
from pathlib import Path
import sys
import time
import zlib

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'film'), str(ROOT / 'film' / 'foss')]
from placement import MAIN, SIDE
from falls import flow


def snapshot(collection):
    crc = 0
    for obj in collection.objects:
        mesh = obj.data
        for points, name, width in ((mesh.vertices, 'co', 3),
                                    (mesh.attributes['hydro'].data, 'color', 4)):
            data = np.empty(len(points) * width, dtype='f')
            points.foreach_get(name, data)
            assert np.isfinite(data).all(), (obj.name, name)
            crc = zlib.crc32(data, crc)
        for name in ('shelter', 'bow', 'wetEdge', 'pocket'):
            if name not in mesh.attributes:
                continue
            values = np.empty(len(mesh.vertices), dtype='f')
            mesh.attributes[name].data.foreach_get('value', values)
            assert np.all((values >= 0) & (values <= 1)), (obj.name, name)
            crc = zlib.crc32(values, crc)
        if obj.name.startswith('Recirculation'):
            # The tiny central ring must have no angular height spikes.
            count = 164
            verts = np.array([mesh.vertices[i].co[:] for i in range(count)])
            assert np.ptp(verts[:, 2]) < .1, obj.name
    return crc


curve, clock, u, _ = flow.main_path(MAIN, 384)
assert np.all(np.diff(clock) > 0)
height = np.asarray(MAIN['pool'])[2]
impact = np.searchsorted(-curve[:, 2], -height)
assert np.all(np.diff(curve[clock >= 0, 2]) < 0)
assert np.linalg.norm(curve[np.argmin(abs(clock))] - MAIN['lip']) < 1e-5
speed = np.linalg.norm(np.gradient(curve, clock, axis=0), axis=1)
seconds = np.interp(-height, -curve[:, 2], clock)
print(f'Lip to pool {seconds:.3f} s. Entrance {speed[impact]:.2f} m/s.')
side, clock, u, _ = flow.side_path(SIDE, 650)
assert np.all(np.diff(clock) > 0) and np.isfinite(side).all()
assert np.linalg.norm(side[-1] - SIDE['pool']) < 1e-5
speed = np.linalg.norm(np.gradient(side, clock, axis=0), axis=1)
print(f'Side fall peak {speed.max():.2f} m/s. Shelf average {speed[(u>3) & (u<5)].mean():.2f} m/s.')
assert speed[(u>1.5) & (u<1.9)].mean() > speed[(u>3) & (u<5)].mean()

if (ROOT / 'work/foss/blocks.npz').exists():
    # Match the terrain module's material slot without loading its full mesh.
    material = bpy.data.materials.new('Wet rock test')
    blocks = bpy.data.meshes.new('blocks')
    blocks.materials.append(material)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new('blocks',blocks))

collection = flow.build(MAIN, SIDE)
print(len(collection.objects), 'objects,',
      sum(len(obj.data.vertices) for obj in collection.objects), 'vertices')
previous = {}
frames = list(range(1,529)) if '--all-frames' in sys.argv else [1, 175, 260, 348, 390, 528, 354]
frames += [175, 1, 348, 260, 528]
for frame in frames:
    bpy.context.scene.frame_set(frame)
    start = time.monotonic()
    flow.update(frame)
    for shader in flow._materials.values():
        assert abs(shader.clock.default_value-frame/24.) < 1e-5
    duration = time.monotonic() - start
    crc = snapshot(collection)
    if frame in previous:
        assert crc == previous[frame], (frame, crc, previous[frame])
    else:
        assert crc not in previous.values()
    previous[frame] = crc
    print(f'{frame:04d} {duration:.3f}s {crc:08x}', flush=True)
print('PASS. No invalid points. Repeated frame geometry and attributes agree.')
