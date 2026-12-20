"""Read the 12 reference tiles with Rasterio's bundled GDAL. Emit local projected vectors."""
from pathlib import Path
import ctypes as C, json, math
from collections import Counter
import numpy as np, rasterio
from pyproj import Transformer
from shapely.geometry import shape,mapping
from shapely.ops import transform
from PIL import Image, ImageDraw, ImageFont
R=Path('refs/flam')
W=Path('work/flam')
P,I,S=C.c_void_p,C.c_int,C.c_char_p
lib=C.CDLL(str(next((Path(rasterio.__file__).parents[1]/"rasterio.libs").glob('libgdal*.so.*'))))
def g(name,ret,*a):
 f=getattr(lib,name);f.argtypes=a;f.restype=ret;return f
g('GDALAllRegister',None)()
def read(fn):
 a,b=map(int,fn.stem.split('-'))
 options=(S*4)(f'X={a}'.encode(),f'Y={b}'.encode(),b'Z=14',None)
 ds=g('GDALOpenEx',P,S,I,P,P,P)(str(fn).encode(),4,None,options,None)
 assert ds
 for i in range(g('GDALDatasetGetLayerCount',I,P)(ds)):
  l=g('GDALDatasetGetLayer',P,P,I)(ds,i)
  name=g('OGR_L_GetName',S,P)(l).decode()
  if name not in ('water','waterway','building','transportation','landcover','landuse','transportation_name','park','place','poi'):continue
  while f:=g('OGR_L_GetNextFeature',P,P)(l):
   if geom:=g('OGR_F_GetGeometryRef',P,P)(f):
    st=g('OGR_G_ExportToJson',P,P)(geom)
    data=json.loads(C.string_at(st))
    g('VSIFree',None,P)(st)
    attrs={}
    for k in ['class','subclass','name','render_height','brunnel','service','layer','surface']:
     j=g('OGR_F_GetFieldIndex',I,P,S)(f,k.encode())
     if j>=0 and (v:=g('OGR_F_GetFieldAsString',S,P,I)(f,j)): attrs[k]=v.decode()
    yield name,attrs,shape(data)
   g('OGR_F_Destroy',None,P)(f)
 g('GDALClose',None,P)(ds)
def main():
 trs=Transformer.from_crs(3857,25832,always_xy=True)
 def project(x,y):
  x,y=trs.transform(x,y);return np.round(np.array(x)-397300,3),np.round(np.array(y)-6747600,3)
 records=[]
 for f in sorted((R/'osm').glob('*.pbf')):
  for name,attrs,geom in read(f):
   p=transform(project,geom)
   if not p.is_empty:records.append([name,attrs,mapping(p)])
 print(Counter((n,d.get('class','')) for n,d,p in records),records[0][2]['coordinates'][0][:3])
 json.dump(records,open(W/'map.json','w'),ensure_ascii=False)
 draw(records)
def draw(records):
 w,h=1600,2100
 im=Image.new('RGB',(w,h),'#eae7d6');d=ImageDraw.Draw(im)
 def xy(x,y):return int(w//2+x),int(h//2+100-y)
 for kind in ['landcover','landuse','water','waterway','transportation','building','poi','place']:
  for n,m,g in records:
   if n!=kind:continue
   cls=m.get('class','')
   for geo in getattr(shape(g),'geoms',[shape(g)]):
    if geo.geom_type=='Polygon':
     color=dict(building='#ac5744',water='#7298ac',landuse='#dcdbba',landcover='#a0b68c').get(kind,'#888888')
     if cls in ('grass','farmland','meadow'):color='#c8d792'
     d.polygon([xy(*v) for v in geo.exterior.coords],fill=color,outline='#6e503a' if kind=='building' else None)
    if geo.geom_type=='LineString':
     width=2 if cls in ('path','track','service') else 4
     d.line([xy(*v) for v in geo.coords],fill=('#231e1b' if cls=='rail' else '#777468' if cls!='path' else '#c3976c') if kind=='transportation' else '#537b9d',width=width)
    if geo.geom_type=='Point' and m.get('name'):d.text(xy(geo.x,geo.y),m['name'],fill='black',stroke_width=2,stroke_fill='white')
 for x in range(-800,800,100):
  for y in range(-900,1200,100):
   i,j=xy(x,y)
   d.line((i-6,j,i+6,j),'#807c70',1);d.line((i,j-6,i,j+6),'#807c70',1)
   d.text((i+3,j+2),f'{x},{y}',fill='black',stroke_width=1,stroke_fill='white')
 im.save(W/'map.png')
if __name__=='__main__':main()
