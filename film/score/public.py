"""Web edition. Rebuild every environment stem without the trip recording."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from . import studio, banks, distance, undertow
from .footfall import cut
from .prepare import read

def mountain_water(x):
    """Independent broad water bed. Mix a low wall return and a wider spray."""
    rng = np.random.default_rng(713)
    x = x[:studio.sample(45.)]
    noise = rng.normal(size=x.shape)
    low = studio.filt(noise, (36, 246), 'bandpass')
    mid = studio.filt(noise, (84, 1710), 'bandpass')
    air = studio.filt(noise, (620, 9300), 'bandpass')
    motion = studio.filt(rng.normal(size=(len(x),1)), .604, 'lowpass')
    drift = 1 + .063*np.tanh(motion/studio.rms(motion))
    broad = studio.setgain(low, -21.5) + studio.setgain(mid, -24.1) + studio.setgain(air, -30.)
    texture = studio.setgain(studio.filt(x, (62, 11800), 'bandpass'), -23.2)
    return (texture + drift*broad).astype('f')

def make():
    # Isolate the mix and resolve only the listed Foley and instrumental inputs.
    base = Path('work/score')
    out = Path('work/github/work/score')
    out.mkdir(parents=True, exist_ok=True)
    (out/'field').mkdir(exist_ok=True)
    for name in [433589,370870,548235,403050,380683,815761,316919,802067,588180]:
        rel = f'field/{name}.wav'
        target = out/rel
        if not target.exists():
            target.hardlink_to(base/rel)
        assert target.samefile(base/rel)
    score = out/'score.wav'
    if not score.exists():
        score.hardlink_to(base/'score.wav')
    assert score.samefile(base/'score.wav')
    # Use the original footfall timing. The two foot samples are CC0.
    steps = cut()
    studio.W = banks.W = undertow.W = distance.W = out
    studio.save('steps',steps)
    hz,x = read(out/'field/588180.wav')
    assert hz == studio.RATE and len(x) >= studio.sample(45.)
    # The old edit looks for a bed by this name, scoped to this new directory.
    replacement = out/'voring.wav'
    assert not replacement.is_symlink()
    if replacement.exists():
        assert replacement.stat().st_nlink == 1
    wavfile.write(replacement, hz, mountain_water(x))
    banks.bed()
    undertow.final()
    distance.make()

if __name__ == '__main__':
    make()
