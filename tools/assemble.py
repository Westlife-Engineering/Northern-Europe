"""Join the original HD stream from its numbered parts and verify all bytes."""
from pathlib import Path
import hashlib, tempfile, os
root = Path(__file__).resolve().parents[1]
out = root / 'Impressions-of-Norway-HD.mp4'
expected = 'a4332d536a3a3ac29b69854c0657539479228d4e3623274b0fa30b36ce7a65d4'
def check(f):
    with f.open('rb') as data:
        h = hashlib.sha256()
        for block in iter(lambda: data.read(1048576), b''):
            h.update(block)
    if h.hexdigest() != expected:
        raise ValueError('HD file differs from the published movie. Check each reel against SHA256SUMS.')
if not out.exists():
    tmp = tempfile.NamedTemporaryFile(dir=root,delete=False)
    try:
        with tmp:
            for i in range(6):
                tmp.write((root/'cinema'/f'reel-{i:02d}').read_bytes())
        check(Path(tmp.name))
        if not out.exists():
            os.replace(tmp.name,out)
    finally:
        Path(tmp.name).unlink(missing_ok=True)
check(out)
print(out,'verified',out.stat().st_size,'bytes')
