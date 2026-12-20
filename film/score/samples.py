"""Small local selection of individual CC0 notes for the original score."""
import json,urllib.parse,re
from pathlib import Path
root=Path('refs/score')
inventory=[]
for db,repo in [('VCSL','VCSL'),('vsco','VSCO-2-CE')]:
    js=json.load(open(root/(db+'.json')))
    for ent in js['tree']:
        fn=ent['path']
        if 'size' not in ent:continue
        nm=fn.split('/')[-1]
        part=None
        if fn.lower() in ('license','readme.md','readme.txt'):
            dest=root/(repo+'-'+nm+'.txt')
        elif fn.endswith('.wav'):
            if 'Steinway B/NoSus' in fn and '_vl2_' in nm:part='key'
            if 'Steinway B/Sus' in fn and '_vl3_' in nm:part='sustain'
            if 'Folk Harp' in fn and '_v2_' in nm:part='harp'
            if 'Strings/Cello Section/susvib' in fn and '_v1_' in nm:part='vc'
            if 'Strings/Viola Section/susvib' in fn and '_v1_' in nm:part='va'
            if 'Strings/Violin Section/susVib' in fn and '_v1' in nm:part='vn'
            if 'Strings/Solo Contrabass/SusNV' in fn and '_v1_' in nm:part='cb'
            if 'Solo Violin/Arco Vib' in fn and nm.endswith('_p.wav'):part='solo'
            if not part:continue
            note=re.search(r'_([A-G])([#b]?)(-?\d)_',nm)
            if not note:continue
            name,alt,octave=note.groups()
            pred=(int(octave)+1)*12+'C.D.EF.G.A.B'.index(name)+{'':0,'#':1,'b':-1}[alt]
            if part in ('key','sustain') and not 33<=pred<=84:continue
            dest=root/part/nm.replace('#','s')
            dest.parent.mkdir(exist_ok=True)
        else:continue
        link='https://cdn.jsdelivr.net/gh/sgossner/'+repo+'@master/'+urllib.parse.quote(fn)
        item={'repo':repo,'commit':js['sha'],'size':ent['size'],'sha':ent['sha'],'url':link,'file':str(dest),'part':part,'nominal':pred if part else None}
        inventory.append(item)
        if not dest.is_file() or dest.stat().st_size!=item['size']:print(link,dest,ent['size'])
json.dump(inventory,open(root/'inventory.json','w'),indent=1)
