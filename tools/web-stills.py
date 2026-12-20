"""Pack original rendered stills. No photographic references or external requests."""
from pathlib import Path
import base64, json, io
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
from textwrap import dedent

places = [
(29, 'Fossli', '高原上的小径', '沿着栈道看去，还能认出对面山脚下的大路。白水藏在栏杆下方。'),
(106, 'Fossli', '栏角', '网格后先露出一段远河，近处的扶手还停在胸前。'),
(132, 'Fossli', '两条来水', '过了扶手，左边的水从苔面前滚出去。右边还只能看到细细的一截。'),
(175, 'Vøringsfossen', '崖口', '看水面与对岸的交界。暗水探进石缝里，白色的浪头贴着湿岩返上来。'),
(342, 'Vøringsfossen', '落潭', '透过飞雾能看见后面的石滩。水流的方向到了这里才缓下来。'),
(388, 'Tysvikjo', '岩台', '右边的水束落到黑色的石尖，两股水在下一道岩坎又汇在一起。'),
(415, 'Måbødalen', '双瀑', '两处水声叠在一起，目光沿着潭后的河弯慢慢移开。'),
(528, 'Måbødalen', '向远处去', '远处的水变成一条细线。下一刻，另一条河的声音已到耳边。'),
(577, 'Flåmselvi', '石后的急流', '顺着蕨叶看过去，水绕过主石，背水面留下一小片青色的回流。'),
(706, 'Lunden', '风过草坡', '草叶先弯，花茎跟着偏了一下。隔着篱笆，红屋在路的另一边。'),
(721, 'Flåmsdalsvegen', '走到路边', '红屋挪到了身旁。人行横道标志、路灯和山壁把视线引向前方。'),
(742, 'Lunden', '院子', '沿村路走过庭院。近处的树篱往左下角退去，木屋却向右移动。'),
(775, 'Lunden', '转身', '右边的窗还在阴影里，二楼左窗先接到了一片天光。'),
(795, 'Brekkefossen', '屋檐上方', '山壁上出现了白水。先沿着屋檐找它，再顺着树梢往上看。'),
(869, 'Brekkefossen', '仰望', '山口已经看全。右下还留着一截屋顶，烟囱衬出了山的高度。'),
(917, 'Flåmsbana', '列车过弯', '从近处的枝叶间望出去，铁轨、河岸与公路在谷底各自转弯。'),
(997, 'Haugen bru', '停步', '路边的脚步声已经停下，水声绕过浅滩，沿着对岸的草坡传来。'),
(1129, 'Flåm', '回弯', '云隙中露出一点光。琴声渐远，留一会儿听河水。')]
dest=Path('stills')
dest.mkdir(exist_ok=True)
def plate(item):
    f,*rest=item
    with Image.open(f'dist/frames/{f:04}.png') as im:
        assert im.size==(3840,2160)
        im=im.convert('RGB')
        im.save(dest/f'{f:04}.jpg',quality=93,optimize=True,subsampling=0)
        thumb=im.resize((1600,900),Image.Resampling.LANCZOS)
        b=io.BytesIO()
        thumb.save(b,format='JPEG',quality=88,optimize=True)
        return [f,*rest,base64.b64encode(b.getvalue()).decode()]
with ThreadPoolExecutor(max_workers=3) as pool:
    data=list(pool.map(plate,places))
montage=Image.new('RGB',(1928,724),'#152222')
for i,f in enumerate([106,415,577,706,869,1129]):
    with Image.open(dest/f'{f:04}.jpg') as im:
        montage.paste(im.resize((640,360),Image.Resampling.LANCZOS),(644*(i%3),364*(i//3)))
montage.save('route.jpg',quality=92,subsampling=0,optimize=True)
tpl=Path('film/finish/album-template.html')
if tpl.is_file():
    Path('Norway-Walk.html').write_text(tpl.read_text().replace('/*STILLS*/[]', json.dumps(data, ensure_ascii=False)))

# Include only the lettering used in these pages. Keep the modified font name
# separate from the OFL source and include the original notice with both pages.
from fontTools import subset
from fontTools.ttLib import TTFont
import re
player=Path('cinema/Watch-HD.html')
base=re.sub(r'<!--font-->.*?<!--/font-->','',player.read_text(),flags=re.S)
needed=tpl.read_text()+base+str(places)
font=TTFont('refs/type/NotoSansCJKsc-Regular.otf',recalcTimestamp=False)
copyrights=font['name'].getDebugName(0)
s=subset.Subsetter()
s.populate(unicodes={ord(c) for c in needed if ord(c)>=0x3000})
s.subset(font)
for item in font['name'].names:
    label={1:'Valley Text',2:'Regular',3:'Valley Text Regular',4:'Valley Text Regular',6:'ValleyText-Regular'}.get(item.nameID)
    if label:item.string=label.encode(item.getEncoding())
top=font['CFF '].cff
top.fontNames=['ValleyText-Regular']
top.topDictIndex[0].FamilyName='Valley Text'
top.topDictIndex[0].FullName='Valley Text Regular'
buf=io.BytesIO();font.save(buf)
otf=base64.b64encode(buf.getvalue()).decode()
notice=copyrights+'\n'+Path('refs/type/sans-license.txt').read_text()
css='<!--font--><!--'+notice.replace('--','—')+'--><style>@font-face{font-family:Valley;src:url(data:font/otf;base64,'+otf+') format("opentype")}body,h1,h2,nav,button,label,article,section,footer,small{font-family:Valley,Georgia,serif}</style><!--/font-->'
for path,html in [(player,base),(Path('Norway-Walk.html'),Path('Norway-Walk.html').read_text())]:
    path.write_text(html.replace('</head>',css+'</head>'))
