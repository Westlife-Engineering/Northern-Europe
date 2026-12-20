"""An acoustic chamber, 48-kHz stereo. All times in seconds, pitch in MIDI."""
from pathlib import Path
from functools import lru_cache
from fractions import Fraction
import numpy as np, math, json
from scipy import signal
from scipy.io import wavfile
from .prepare import read,rms,W
RATE=48000
def sample(t):return int(round(t*RATE))
def silent(duration=50):return np.zeros((sample(duration),2),'f')
def axis(t):return np.arange(sample(t),dtype='d')/RATE
def amp(decibel):return 10.**(decibel/20.)
def steps(t,k,v):
    """Slope-continuous joins at control points."""
    x=np.interp(t,k,np.arange(len(k)))
    i=np.minimum(x.astype('i'),len(k)-2)
    t=x-i
    a=np.array(v,dtype='f')
    return a[i]+(a[i+1]-a[i])*(t*t*(3-2*t))
def env(v,k,d):return steps(np.arange(len(v),dtype='d')/RATE,k,d).astype('f')[:,None]
def loud(a):return 20*np.log10(max(rms(a),1e-9))
def setgain(a,target):return (a*amp(target-loud(a))).astype('f')
def save(file,v):
    print(file,round(loud(v),1),'rms,',round(20*np.log10(np.abs(v).max()+1e-10),2),'peak',flush=True)
    wavfile.write(W/(file+'.wav'),RATE,v.astype('f'))
def plus(track,time0,v,gain=1.0):
    offset=sample(time0)
    a=max(offset,0); b=min(len(track),offset+len(v))
    if b>a:track[a:b]+=v[a-offset:b-offset]*gain
def filt(v,frequency,mode='lowpass',order=2):
    coef=signal.butter(order,frequency,btype=mode,fs=RATE,output='sos')
    return signal.sosfilt(coef,v,axis=0).astype('f')
def space(v,pos=0.,width=.85):
    mid=(v[:,0]+v[:,1])*.5
    side=(v[:,0]-v[:,1])*width*.5
    return np.column_stack([(mid+side)*math.sqrt(1-pos),(mid-side)*math.sqrt(1+pos)]).astype('f')
def resample(v,ratio):
    r=Fraction(float(ratio)).limit_denominator(1500)
    return signal.resample_poly(v,r.numerator,r.denominator,axis=0).astype('f')
def chamber(v,rt=3.9,seed=87120,delay=.036):
    # A double-height room with early lateral reflections and a diffused field.
    ir=silent(rt+.15)
    rng=np.random.default_rng(seed)
    t=np.maximum(0.,axis(rt+.15)-delay)
    inc=1.-np.exp(-t*18.)
    spread=np.exp(-t*6.91/rt)
    for freq,power,damp in [(500,.49,.89),(2850,.8,1.16),(6300,.25,1.74),(11820,.115,3.69)]:
        y=filt(rng.normal(size=ir.shape),freq)
        ir+=y/(rms(y)*np.sqrt(RATE))*power*(spread**damp*inc)[:,None]
    ir=filt(ir,99.,'highpass')
    for u,p,side in [(0,.11,0),(.007,.126,1),(.017,.092,0),(.022,.074,1),(.038,.072,0),(.039,.062,1),(.054,.04,1)]:
        ir[sample(u+delay),side]+=p
    dry=space(v,.0,.45)
    wet=signal.oaconvolve(dry,ir,axes=0)[:len(v)]
    return setgain(wet,loud(v))
class Ensemble:
    def __init__(self):
        self.parts=json.load(open(W/'patches.json'))
        self.tracks={name:silent() for name in self.parts}
        self.events=[]
    @lru_cache(maxsize=90)
    def choose(self,part,n):
        hit=part in ('key','sustain','harp')
        info=min(self.parts[part],key=lambda x:abs(x['key']-n))
        offset=n-info["pitch"]
        hz,v=read(info['file']);start=info['start']
        v=v[start:start+hz*10]/info['vol']
        v=resample(v,(RATE/hz)*2.**(-offset/12))
        return v
    def note(self,part,t,n,dur,db,attack=None,release=None):
        # A part's db refers to the measured energy shortly after its attack.
        v=self.choose(part,n)
        hit=part in ('key','sustain','harp')
        if attack is None:attack=.0011 if hit else min(.705,dur*.295)
        if release is None:release=.349 if hit else min(.77,dur*.32)
        length=min(len(v),sample(dur+release))
        if not length:return
        v=v[:length]
        end=length/RATE
        if hit:
            shape=env(v,[0,attack,end-release,end],[0,1.,.927,0.])
            x=(np.arange(length,dtype='f')/RATE)[:,None]
            shape*=np.exp(-x*(.086 if part=='harp' else .069))
        else:
            shape=env(v,[0,attack,(end-release)*.63+attack*.37,end-release,end],[0,.79,1.07,.802,0])
        plus(self.tracks[part],t,shape*v*amp(db))
        self.events.append([t,part,n,dur,db,attack,release])
    def print_score(self):
        out=silent()
        positions={'cb':.076,'vc':.254,'va':.104,'vn':-.288,'solo':-.106,'harp':-.192,'key':.006,'sustain':-.02}
        for part,pos in positions.items():
            v=self.tracks[part]
            v=space(v,pos,.69)
            v=filt(v,26 if part in ('cb','vc','sustain') else 65,'highpass',2)
            if part in ('vn','va','solo','vc'):
                # Diffuse the bite of a close bow using the back wall return.
                v=.45*v+.55*filt(v,2780 if part=='solo' else 3480)
            if part in ('sustain','key'):
                v=.681*v+.319*filt(v,1890)
            self.tracks[part]=v
            out+=v
        save('stage',out)
        send=silent()
        for name,amount in zip(positions,[.62,.814,.86,.98,1.165,.991,.61,.842]):send+=self.tracks[name]*amount
        wet=chamber(send,4.15)
        save('hall',wet)
        score=out+.743*wet
        with open(W/'events.csv','w') as f:
            f.write('start,voice,midi,length,db,swell,decay\n')
            for event in sorted(self.events):f.write(','.join(map(str,event))+'\n')
        return score
