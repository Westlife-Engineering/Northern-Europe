from pathlib import Path
import json,sys,base64,hashlib
for item in json.load(open('refs/score/inventory.json')):
 p=Path(item['file'])
 if not p.exists() or p.stat().st_size!=item['size']:
    h=item['sha'];src=Path('work/score/'+h+'.json')
    if not src.is_file():
        print('https://api.github.com/repos/sgossner/'+item['repo']+'/git/blobs/'+h,src)
        continue
    p.write_bytes(base64.b64decode(json.load(open(src))['content']))
 content=p.read_bytes()
 assert hashlib.sha1(b'blob '+str(len(content)).encode()+b'\0'+content).hexdigest()==item['sha'],p
