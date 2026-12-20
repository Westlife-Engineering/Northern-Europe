"""Catalogue the fixed inputs and archive source snapshots. Never include raw video,
private sound recordings, account information, executables or reference photos.
For the local checksum catalogue run from the root of Northern-Europe.
"""
import argparse,hashlib,tarfile,os,sys
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('folder',type=Path)
p.add_argument('--source-only',action='store_true')
a=p.parse_args()
folder=a.folder.resolve()
assert Path.cwd() in folder.parents
folder.mkdir(exist_ok=True,parents=True)
def tree(root):
    root=Path(root)
    assert root.is_dir(),root
    return {f for f in root.rglob('*') if f.is_file() and not f.is_symlink()
            and '__pycache__' not in f.parts and not f.name.endswith(('.bak','.log','.tmp','.pyc'))}
def sources(root):
    return {f for f in tree(root) if f.suffix in {'.py','.cu','.sh','.txt','.md','.json','.html','.css','.js'}}
src=sources('film')|sources('tools')
src|={Path(x) for x in ['.local/runtime/cuda.py','README.md','AGENTS.md','REFERENCES.md','PROMPT.md']}
src|=set(Path('notes').glob('*.md'))
src|=set(Path('work/flam/parting').glob('*.cu'))|{Path('work/flam/parting/pack.py')}
data=set()
for take in ('rill7','walk21','walk23','rail10','brook16'):
    root=Path('work/takes')/take
    src |= sources(root/'film') | {root/'time'}
    data |= tree(root)-src
    if take!='rill7':
        assert (root/'refs').resolve()==Path('refs').resolve()
        src.add(root/'refs')
base=Path('work/foss/archive/master06')
src |= sources(base/'film')|{base/'manifest.sha256'}
data |= tree(base)-src
for area,tag in [('seam','v6'),('chute','v4'),('fell','v3')]:
    d=Path('work')/area
    src |= set(d.glob('*.py'))|{d/'README.md',d/(tag+'-all.csv')}
    src |= set(d.glob('*.sha256'))
src |= {Path('work')/name for name in ('seam/rock6.npz','fell/v2.npz','fell/insert.npz')}
d=Path('work/parking')
src |= set(d.glob('*.py'))|{d/'cpu.sh'}|set(d.glob('v2-*.csv'))|set(d.glob('*.md'))
for extra in ('foothill','privet','veranda','ascend'):
    d=Path('work')/extra
    src|=set(d.glob('*.py'))|set(d.glob('*.md'))
for path in ('refs/flam/ph','refs/valley/ph','refs/type','refs/score',
             'work/veranda/probes','work/flam/channel2/cache','work/flam/channel2/suds',
             'work/river/skin','work/river/spray','work/river/rollers'):
    data |= tree(path)
for name in ('surface.npz','district.json','map.json','alignment.npy','parting/sky.hdr','parting/sun.png',
             'sash-gable.exr','sash-north.exr','reflection.exr','channel2/in.f32','channel2/reefs.npy','channel2/active.i32'):
    data.add(Path('work/flam')/name)
data.add(Path('work/score/mix7.wav'))
assert not src&data
manifest=folder/'inputs.sha256'
def digest(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file,'sha256').hexdigest()
if not a.source_only:
    tmp=manifest.with_suffix('.tmp')
    n=0
    with tmp.open('w') as f:
        for path in sorted(data):
            assert path.is_file() and Path.cwd() in path.resolve().parents
            n+=path.stat().st_size
            print(digest(path),'',path,file=f)
    tmp.replace(manifest)
    print(len(data),'input files',n,'bytes')
else:
    assert {str(p) for p in data}=={line[66:] for line in manifest.read_text().splitlines()}
target=folder/'Norway-Sources.tar.gz'
tmp=target.with_suffix('.tmp')
def clean(info):
    info.uid=info.gid=0
    info.uname=info.gname=''
    return info
with tarfile.open(tmp,'w:gz',compresslevel=7,dereference=False) as package:
    for path in sorted(src):
        assert not path.is_absolute() and '..' not in path.parts and 'private' not in path.parts
        if path.is_symlink():assert os.readlink(path)=='../../../refs'
        else:assert path.is_file() and path.stat().st_size<10*1024**2,path
        package.add(path,arcname=str(path),recursive=False,filter=clean)
    package.add(manifest,arcname='inputs.sha256',filter=clean)
with tarfile.open(tmp) as check:
    members=check.getmembers()
    assert len(members)==len(src)+1
    for member in members:
        if member.isfile():
            p=manifest if member.name=='inputs.sha256' else Path(member.name)
            assert check.extractfile(member).read()==p.read_bytes()
tmp.replace(target)
print(len(members),'source entries',target.stat().st_size,'bytes')
