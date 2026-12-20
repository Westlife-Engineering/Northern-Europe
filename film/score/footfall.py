"""Soft rubber tread crossing the fine gravel beside the lane.
The two alternating foot strikes are timed from the camera rig's gait.
"""
from .studio import *
from film.flam.walk import stride
from scipy.optimize import brentq

def take(v,t,duration):
    return v[sample(t):sample(t)+sample(duration)].copy()
def cut():
    stone=read(W/'field/316919.wav')[1]
    sand=read(W/'field/802067.wav')[1]
    r=np.random.default_rng(1892)
    # Peak times on the field recordings. The high scrape is very quiet
    # on damp chipseal, compared to the low contact sound.
    kicks=[128.37,128.81,129.2,129.645,130.085,130.56,131.02,131.495,132.325,132.76,133.23,133.63,134.085]
    grit=[44.09,44.52,45.615,46.55,47.65,49.235,49.78,50.285,51.78,52.42,53.49,54.05,45.10]
    sky=silent()
    starts=[]
    for i,(s1,s2) in enumerate(zip(kicks,grit)):
        ts=brentq(lambda f:stride(f)-i,700,903)
        contact=(ts-1.)/24.-.033+1.67/343.
        starts.append(contact)
        pos=.121*(-1)**i
        a=take(stone,s1-.109,.344);b=take(sand,s2-.109,.344)
        b=filt(b,(145.,7335.),'bandpass',2)
        a=filt(a,(69.,5609.),'bandpass',2)
        v=space(setgain(a,-2.7)+setgain(b,r.uniform(-5.23,-4.27)),pos,.369)
        # Keep shoe leather well beneath the nearby water and strings.
        v=filt(v,4560.)
        v=np.tanh(v*.151)/.151
        v*=env(v,[0.,.032,.127,.249,.344],[0.,.758,1.,.57,0.])
        level=[-52.,-44.,-42.,-42.84,-40.92,-42.38,-41.87,-43.65,-43.28,-45.66,-48.3,-52.,-65.][i]
        plus(sky,contact-.109,setgain(v,level))
    print('Heel strike, s', np.round(starts,4))
    # Faint response from the façades and a distant return from the valley.
    v=sky.copy()
    plus(v,28.42+.097,filt(sky[sample(28.42):sample(37.3)],1852),.093)
    v+=.179*chamber(sky,1.204,8213,.139)
    return v
if __name__=='__main__':
    v=cut()
    save('steps',v)
    score=read(W/'score.wav')[1]
    amb=read(W/'atmos.wav')[1]
    for i,d in enumerate([-.4,1.82,3.61]):
        g=filt(.91*score+.884*(amb+amp(d)*v),27.,'highpass',2)
        g*=env(g,[0,.108,49.847,49.999],[0.,1.,1.,0.])
        save('walk'+str(i),g)
