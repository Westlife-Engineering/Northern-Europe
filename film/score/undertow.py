"""Alternative perspective on the 5 1/2 second run of rapids."""
from .studio import *
from .banks import layer
def rapid(soften=False):
    # Match changes to the original layers, leaving every edit outside intact.
    cut=silent()
    for name,drop,offset,points,freq,pan,width,stretch in (
        ('field/433589',-1.91,4.606,
         [(21.55,-79),(21.981,-31.44),(22.237,-29.17),(23.516,-28.89),(25.27,-29.19),(25.91,-29.77),(26.028,-30.48),(26.21,-29.921),(27.431,-30.31),(27.85,-34.38),(29.66,-74)],(132,9711),.08,.89,.94),
        ('field/370870',-3.84,4.61,[(21.911,-80),(22.402,-35.142),(23.24,-34.49),(25.32,-34.74),(25.84,-35.87),(25.946,-37.36),(26.085,-37.72),(26.233,-36.51),(27.18,-37.38),(27.87,-70)],(168,9300),-.241,.79,1.18)):
        y=silent()
        layer(y,offset,read(W/(name+'.wav'))[1],points,freq,pan,width,stretch)
        gain=amp(drop)
        if soften:
            gain=gain*env(y,[0,22.31,22.5,22.951,23.132,25.835,25.94,26.077,26.22,50],
                            amp(np.array([0,0,-1.35,-1.48,0,0,-1.775,-1.56,0,0])))
        cut+=(gain-1.)*y
    # Two sources, their forces alternating. Keep the nearby, sharp gurgle
    # in the high register, with rock reflections further across the current.
    r=read(W/'voring.wav')[1]
    layer(cut,30.15,r,[(21.712,-75),(22.331,-28.479),(23.459,-29.441),(24.572,-27.812),
         (25.47,-28.788),(26.404,-27.792),(27.326,-28.013),(28.794,-69)],(75.,4952.),-.308,.862,1.295)
    us=read(W/'field/433589.wav')[1]
    layer(cut,20.842,us,[(21.8,-72),(22.307,-36.398),(23.779,-35.912),(25.001,-37.574),
         (25.907,-35.172),(26.887,-36.71),(28.162,-71)],(293.,3304.),.408,.931,.746)
    return cut

def stems(b):
    eff=read(W/'atmos.wav')[1]+amp(1.82)*read(W/'steps.wav')[1]
    if b:eff+=rapid(soften=b==2)
    music=read(W/'score.wav')[1]
    tail=env(music,[0,.108,49.847,49.999],[0.,1.,1.,0.])
    return [tail*filt(v,27.,'highpass',2) for v in (.91*music+.884*eff,.91*music,.884*eff)]
def final():
    mix,music,world=stems(2)
    assert np.abs(mix-music-world).max()<4.e-7
    save('mix6',mix)
    save('ambience6',world)
    save('music6',music)
if __name__=='__main__':
    (W/'proof').mkdir(exist_ok=True)
    final()
    for alt in [False,True]:
        g,score,location=stems(alt)
        assert np.abs(g-score-location).max()<4.e-7
        if not alt:assert np.array_equal(read(W/'walk1.wav')[1],g)
        save('proof/'+('l' if alt else 'p'),g)
