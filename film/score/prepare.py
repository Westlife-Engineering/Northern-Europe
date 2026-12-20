"""Pitch register, onset and gain tables for the CC0 acoustic one-note library."""
import numpy as np,json,warnings
from scipy.io import wavfile
from pathlib import Path
warnings.filterwarnings('ignore',category=wavfile.WavFileWarning)
W=Path('work/score')
W.mkdir(exist_ok=True)
def read(path):
    hz,s=wavfile.read(path)
    k=1 if s.dtype.kind=='f' else 2.**(8*s.itemsize-1)
    v=s.astype('f').reshape(len(s),-1)/k
    return hz,v if v.shape[1]==2 else np.tile(v,(1,2))
def rms(v):return np.mean(v*v,dtype='d')**.5
def build():
    catalog={}
    for f in json.load(open("refs/score/inventory.json")):
        part=f["part"]
        if not part:continue
        file=f['file']
        midi=f["nominal"]+(0 if part in ('key','sustain','solo') else 12)
        hz,v=read(file)
        # Short windows capture hammer noise on piano and the bow intake on strings.
        block=int(hz*.005)
        e=(np.mean(v[:(len(v)//block)*block].reshape(-1,block,2)**2,axis=(1,2)))**.5
        hit=part in ['key','sustain','harp']
        rise=np.where(e>e[:240].max()*(.075 if hit else .15))[0][0]
        start=int(max(0,rise-(1 if hit else 6))*block)
        ref=v[start:start+int(hz*(.57 if hit else 1.84))]
        vol=rms(ref)
        mono=np.mean(ref,axis=1)
        spectrum=abs(np.fft.rfft(mono*np.hanning(len(mono)),n=hz*3))
        partial=np.arange(1,12)
        idx=np.linspace(-.65,.65,131)
        freqs=(440*2.**((midi-69+idx)/12.)*3)[:,None]*partial[None,:]
        y=(np.interp(freqs,np.arange(len(spectrum)),spectrum)/np.sqrt(partial)).sum(1)
        adjust=0 if hit else round(np.sum(y**2 *idx)/np.sum(y**2),4)
        entry={"file":file,"key":midi,"pitch":midi+adjust,"start":start,"vol":float(vol),"seconds":round((len(v)-start)/hz,3)}
        catalog.setdefault(part,[]).append(entry)
    json.dump(catalog,open(W/'patches.json','w'),indent=1)
    for name,group in catalog.items():
        print(name, ' '.join('%d/%+.2f'%(n['key'],n['pitch']-n['key']) for n in sorted(group,key=lambda e:e['key'])))
if __name__=='__main__':build()
