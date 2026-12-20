"""Local manifest for the selected CC0 surfaces and models. No network in Blender."""
from pathlib import Path
import json,sys,hashlib
r=Path('refs/flam/ph')
r.mkdir(exist_ok=True,parents=True)
models={'rock_moss_set_01':4,'rock_moss_set_02':2,'rock_07':2,'boulder_01':2,'fern_02':1,'nettle_plant':1,'weed_plant_02':1,'tree_small_02':1,'grass_medium_01':1}
surfaces={'river_small_rocks':4,'dry_river_pebbles':2,'gravel_road':2,'asphalt_04':2,'leafy_grass':2,'grass_ground':2,'grass_path_3':2,'grey_roof_tiles':2,'roof_slates_02':2,'weathered_plank_siding':2,'coated_pine':2,'bark_willow':2,'rough_wood':2,'gravel_stones':2,'mossy_rock':2,'rock_06':2,'aerial_grass_rock':2}
def output(f,x):
 if not f.is_file() or len(x)>1 and (f.stat().st_size!=x['size'] or hashlib.md5(f.read_bytes()).hexdigest()!=x['md5']):
  f.parent.mkdir(exist_ok=True,parents=True)
  assert x['url'].startswith(('https://dl.polyhaven.org/','https://api.polyhaven.com/')) and '..' not in f.parts
  print(x['url'],f)
for k,s in (models|surfaces).items():
 f=r/(k+'.json')
 if sys.argv[-1]=='meta':
  output(f,{'url':'https://api.polyhaven.com/files/'+k}); continue
 a=json.load(open(f))
 if k in models:
  info=a['blend'][f'{s}k']['blend']; output(r/(k+'.blend'),info)
  for tex,ref in info['include'].items():
   assert tex.startswith('textures/')
   output(r/tex,ref)
 else:
  for item in ['Diffuse','nor_gl','Rough']:
   if item not in a:continue
   v=a[item][f'{s}k']; fmt=next(q for q in ('jpg','png','exr') if q in v); output(r/(k+'_'+item+'.'+fmt),v[fmt])
