"""River bank and railway acoustic perspective. Keep the footsteps and notes."""
from .studio import *
from .banks import layer
from scipy.signal import butter, sosfiltfilt

def perspective(rapids=True,rail=True):
    y=silent()
    def take(n):return read(W/'field'/(str(n)+'.wav'))[1]
    if rapids:
        # Leave individual large air pockets audible but move them underneath
        # the sound of white water of the same scale as the visible wave train.
        reduce=env(y,[0,21.55,21.96,22.35,23.28,24.75,26.34,27.36,28.68,50.],
                     amp(np.array([0.,0.,-.32,-1.21,-1.42,-1.16,-1.32,-1.25,0.,0.])))
        y+=(reduce-1.)*read(W/'river.wav')[1]
        for n,at,drop,points,band,pos,width,ratio in (
          (433589,4.606,-1.91,[(21.55,-79),(21.981,-31.44),(22.237,-29.17),(23.516,-28.89),
            (25.27,-29.19),(25.91,-29.77),(26.028,-30.48),(26.21,-29.921),(27.431,-30.31),
            (27.85,-34.38),(29.66,-74)],(132,9711),.08,.89,.94),
          (370870,4.61,-3.84,[(21.911,-80),(22.402,-35.142),(23.24,-34.49),(25.32,-34.74),
            (25.84,-35.87),(25.946,-37.36),(26.085,-37.72),(26.233,-36.51),(27.18,-37.38),
            (27.87,-70)],(168,9300),-.241,.79,1.18)):
            track=silent()
            layer(track,at,take(n),points,band,pos,width,ratio)
            y+=track*amp(drop)*(amp(-1.69 if n==433589 else -2.94)-1)
        layer(y,4.239,take(588180),
          [(21.835,-79),(22.164,-32.83),(22.547,-28.06),(23.631,-28.51),(24.294,-29.97),
           (25.07,-28.52),(25.748,-29.07),(26.883,-28.154),(27.45,-28.46),(28.687,-79)],
          (93,12980),-.081,.959,1.035)
    if rail:
        # Zero-phase high shelf on a separate stem, not on the score.
        x=read(W/'train.wav')[1]
        bass=sosfiltfilt(butter(2,514,fs=RATE,output='sos'),x,axis=0).astype('f')
        r=env(x,[0,34.009,35.36,37.595,39.687,40.913,41.412,42.05,50],
              [0,0,.37,1.,.95,.53,0.,0.,0.])
        y+=((x-bass)*(amp(-2.95)-1.)+bass*(amp(-1.057)-1.))*r
    return .884*filt(y,27.,'highpass',2)

def make():
    g=perspective()
    music=read(W/'music6.wav')[1]
    ambience=read(W/'ambience6.wav')[1]+g
    mix=read(W/'mix6.wav')[1]+g
    assert np.abs(mix-music-ambience).max()<4.e-7
    for name,track in [('mix7',mix),('ambience7',ambience),('music7',music)]:
        save(name,track)
if __name__=='__main__':make()
