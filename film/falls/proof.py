"""Render selected native-resolution details in the integrated scene."""
from pathlib import Path
import argparse
import json
import sys
import time

import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'film' / 'foss'), str(ROOT / 'film')]
import scene

# Crop boxes in 3840 x 2160, indexed from the top left.
REGIONS = {
    'lip':     ( 250,  470, 1850, 1250),
    'chute':   (1210,  450, 2470, 1660),
    'pool':    (1110,  460, 2730, 1750),
    'pair':    ( 600,  860, 3080, 2100),
    'shelf':   (2090,  690, 3560, 1820),
    'feeder':  (2920,  260, 3830, 2010),
    'full':    (   0,    0, 3840, 2160)
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--lod', type=int, default=1)
    parser.add_argument('--samples', type=int, default=10)
    parser.add_argument('--batch', action='append', nargs=3, required=True,
                        metavar=('REGION', 'FIRST', 'LAST'))
    parser.add_argument('--width', type=int, default=3840)
    parser.add_argument('--shutter', type=float, default=0.)
    parser.add_argument('--all-scene', dest='lite', action='store_false', default=True)
    parser.add_argument('--survey', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    args.frames = [int(first) for _, first, _ in args.batch]
    args.start = min(args.frames)
    scene_data = bpy.context.scene
    start = time.monotonic()
    scene.build(scene_data, args)
    print(f'Built in {time.monotonic() - start:.2f}s', flush=True)
    render = scene_data.render
    render.use_border = render.use_crop_to_border = True
    for name, first, last in args.batch:
        left, top, right, bottom = REGIONS[name]
        render.border_min_x, render.border_max_x = left / 3840, right / 3840
        render.border_min_y, render.border_max_y = 1 - bottom / 2160, 1 - top / 2160
        folder = args.out / name
        folder.mkdir(exist_ok=True, parents=True)
        for frame in range(int(first), int(last)+1):
            dest = (folder / f'{frame:04d}.png').resolve()
            if dest.exists():
                continue
            start = time.monotonic()
            scene.update(scene_data, frame)
            if args.survey:
                import survey
                survey.position(scene_data, frame)
            render.filepath = str(dest.with_name(dest.stem + '.part.png'))
            bpy.ops.render.render(write_still=True)
            if not args.survey:
                # Retain the pose used here even if the camera is edited later.
                dest.with_suffix('.view.json').write_text(
                    json.dumps({'shot':scene.shot(frame),'width':args.width})+'\n')
            Path(render.filepath).replace(dest)
            print(f'{name} {frame:04d} in {time.monotonic() - start:.2f}s', flush=True)


if __name__ == '__main__':
    main()
