"""Stereo print, additive stems and a common-start MIDI note guide."""
from pathlib import Path
import csv,shutil,subprocess,struct,sys
import numpy as np
from scipy.io import wavfile
W=Path('work/score')

def vlq(v):
    assert v>=0
    b=bytes([v&127])
    while v>127:
        v>>=7;b=bytes([128+(v&127)])+b
    return b
def chunk(tag,b):
    return tag+struct.pack('>I',len(b))+b
def track(name,events):
    data=name.encode('ascii')
    b=b'\0\xff\x03'+vlq(len(data))+data
    t=0
    for u,seq in sorted(events):
        b+=vlq(u-t)+seq;t=u
    return chunk(b'MTrk',b+vlq(50_000-t)+b'\xff\x2f\0')
def midi(path):
    # Format 1. 500 ticks per quarter at 120 bpm gives millisecond timing.
    # This is a note-on/length guide. Timbres and automation live in studio.py.
    voice=[('key','Piano',0),('sustain','Piano (pedal)',0),('harp','Harp',46),
        ('cb','Double bass',43),('vc','Celli',42),('va','Violas',41),
        ('vn','Violins',48),('solo','Violin solo',40)]
    records=list(csv.DictReader((W/'events.csv').open()))
    tracks=[track('On the Verge',[(0,b'\xff\x51\x03\x07\xa1\x20')])]
    n=0
    for c,(part,name,prog) in enumerate(voice):
        events=[(0,bytes([192+c,prog]))]
        ends={}
        for r in records:
            if r['voice']!=part:continue
            n+=1
            start=round(1000*float(r['start']))
            note=int(r['midi'])
            gain=round(np.clip(75+(float(r['db'])+29.)*2.9,12,110))
            end=start+round(1000*float(r['length']))
            if note in ends:
                p=ends[note]
                t,data=events[p]
                events[p]=(min(t,start-1),data)
            events.append((start,bytes([144+c,note,gain])))
            ends[note]=len(events)
            events.append((end,bytes([128+c,note,0])))
        tracks.append(track(name,events))
    assert n==len(records)
    path.write_bytes(chunk(b'MThd',struct.pack('>HHH',1,len(tracks),500))+b''.join(tracks))
    print('MIDI guide',n,'notes')
def export(out):
    out.mkdir(exist_ok=True,parents=True)
    ys=[]
    for source,title in [('mix7','Impressions-of-Norway_Mix'),('music7','On-the-Verge_Music'),('ambience7','Impressions-of-Norway_Ambience')]:
        dst=out/(title+'.wav')
        subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(W/(source+'.wav')),
                        '-map_metadata','-1','-c:a','pcm_s24le','-ar','48000','-ac','2',str(dst)],check=True)
        rate,y=wavfile.read(dst)
        assert rate==48000 and y.dtype==np.int32 and y.shape==(2400000,2)
        ys.append(y.astype('i8'))
    lsb=int(np.max(np.abs(ys[0]-ys[1]-ys[2]))>>8)
    assert lsb<=3
    print('Max stem summing error in 24-bit PCM steps',lsb)
    midi(out/'On-the-Verge.mid')
    shutil.copyfile(W/'events.csv',out/'On-the-Verge.csv')
if __name__=='__main__':export(Path(sys.argv[1]))
