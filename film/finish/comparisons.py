"""Offline evidence viewer. These links are local only and never enter dist/."""
from pathlib import Path
import argparse,json
p=argparse.ArgumentParser()
p.add_argument('--plan',default='print')
p.add_argument('--draft',action='store_true')
a=p.parse_args()
frames=Path('work/review/print-stills')
frames.mkdir(exist_ok=True,parents=True)
H='work/foss/compare/hlg/p'
S='refs/flam/site/'
items=[]
def add(f,group,name,ref,note,credit,url=None,rendered=None):
    if not rendered:rendered=str(frames/f'{f:04}.png')
    if isinstance(url,int):
        file=Path(ref).with_name('list')
        url=file.read_text().splitlines()[url-1]
    if url and url.endswith('.url'):url=Path(url).read_text().strip()
    assert Path(ref).is_file()
    items.append(dict(f=f,group=group,name=name,ref=ref,note=note,credit=credit,url=url,rendered=rendered))
def west(f,s,title,note):
    add(f,'Vøringsfossen',title,H+f'{s:02d}.jpg',note,'私人原片 · %02d 秒 · HLG 转 SDR'%s)
west(29,0,'起步','比较高原山脊、栏杆弯折与云底高度。实拍先看远处，虚拟摄影机从坡道更低处出发。')
add(106,'Fossli','隔着栏杆向下看','refs/foss/platform-aspect/p7.jpg','实拍者在扶手正前方，三维机位从左侧斜着走近。实拍俯角更大，能看见潭心。比较金属网、河弯、对岸岩壁和水流的关系。','Per Berntsen · Vøring 2016',7)
west(132,20,'临崖','沿栈道走到栏杆上方，先检查左壁的断口、观景台和下方弯道，再顺水流向下看。')
west(175,28,'瀑唇','比较水流离开岩台时的深色回水与白沫断口。正片使用更长的焦距，构图向主瀑靠近。')
add(175,'Bjoreio','急弯上方俯瞰','refs/foss/reverse-pass/p10.jpg','先看桥下的窄水道，再沿水流转到礁石间的急弯。对照右图露出的两片深水和重新刻过的后岸。航空照片更接近垂直俯拍，水量和季节有差别。','Vøringsfossen · 航拍参考',10)
west(342,41,'落潭','比较撞击中心、喷雾向河槽扩展的方向和两股水的交会。这里有意靠近水面，原片仅用于空间和流态核查。')
west(388,41,'两道水','检查主水束的弯曲、右侧岩台的分流和岸边雾线，比较近岸暗岩露出的宽度。')
west(415,32,'双瀑与河弯','同向俯视。沿着瀑唇、潭心、谷底碎石滩看向折往远处的河道，再放大检查右侧橙色岩台。')
add(415,'Fossli','反看酒店和支瀑','refs/foss/reverse-pass/p4.jpg','从对面越过石槽看酒店和停车场。左图的支瀑在右图的右侧，向下经过浅色岩台，在转折处分股。酒店一侧的观景台位于正片视点后方。','Visit Bergen · Fossli 航拍',4)
west(528,52,'抬头','同向远眺。注意右侧裂隙通向高原的方向、远处山壁在低云下的明度变化和对岸步道。')
add(577,'Flåmselvi','石后的白沫','refs/flam/bubbles/p4.jpg','异地水流参照，只比气泡、水片、回流和暗水的尺度。河石近景在独立河床上模拟，单块石头的位置为创作。','岩间流水 · 形态参照',4)
add(706,'Lunden','草坡望向红屋','refs/flam/houses/p5.jpg','实拍来自铁路一侧，正片视点更低、更近。注意红色山墙、左侧车棚和右侧幼儿园的相对位置。此时焦点还在草间。','Fjord Tours · Flåmsbana',5)
add(721,'Lunden','村路上的横向修补','refs/flam/site/slab.png','路中密封的细缝穿过新旧铺层。实拍镜头朝向路面，取景较低。校核路缘、树篱和围网前草带。','Google Maps · Sykkel mafiaen',S+'slab.url')
add(721,'Lunden','停车位与安全岛','refs/flam/site/parking.png','沿村路再走近一些，可以看见白色掀背车和圆角的石缘。比较轮拱、暗窗、车身与台阶的接触关系。停放角度和车辆细节为估计。','Google Maps · Sykkel mafiaen',S+'parking.url')
add(742,'Lunden','沿着村道','refs/flam/site/eave.png','比较路面修补线、树篱、露台、热泵与校园入口的相对位置。街景比行人视点高，季节、人员和停靠的车辆也不同。','Google Maps · Sykkel mafiaen',S+'eave.url')
add(775,'Lunden','玻璃里的山','refs/flam/site/terrace.png','放大路边的住宅，比较背阴窗的反射、浅色折帘、红色围栏和蓝椅。窗内器物和座位的形制用了推定。','Google Maps · Sykkel mafiaen',S+'terrace.url')
add(795,'Lunden','向西转身','refs/flam/site/porch.png','向西看时，红屋的南、东两墙同时出现，瀑布从山墙左侧进入画面。可核对屋脊两侧的车棚、院子和山谷的高差。','Google Maps · Sykkel mafiaen',S+'porch.url')
add(869,'Brekkefossen','从屋檐看山','refs/flam/houses/p5.jpg','此处用较远的铁路线旁实拍复核山体和瀑布。靠近山墙后，由于视差，瀑布移到房屋左侧，右侧屋面会占据更大画幅。','Fjord Tours · Flåmsbana',5)
add(917,'Flåmsbana','列车驶过','refs/flam/meadow2/p5.jpg','高处向南的远摄对照。核对近处枝叶、弯轨和屋群，右侧河道与山体相交的位置。云影和列车车次均为重新设计。','Flåm · 远摄参考',5)
add(917,'Flåmsbana','弯轨与河堤','refs/flam/rail-final/p11.jpg','另一机位从更偏侧面看列车。近处红黄两栋屋、车身后面的路弯、河道和对岸的草场可以相互定位。重建的远处院落形制和树丛疏密有差异。','Visit Bergen · Flåm 列车',11)
add(997,'Flåmselvi','河谷停步','refs/flam/glimpse/p1.jpg','从 Brekkefossen 步道反看村道和河流，两幅视点相差很大。左侧山脚的路桥、桥西的屋群、河道中间的浅滩是对照锚点。','Glimpse of Freedom · 反向俯视','https://glimpse-of-freedom.de/brekkefossen-wasserfalm-flam/')
add(0,'Haugen bru','桥上反查','refs/flam/site/westover.png','额外的三维勘景机位，从桥面朝木仓和瀑布反拍。可以核对桥栏、山势和仓墙。画幅外的施工边坡和车辙未逐一还原。','Google Maps · Carsten P',S+'westover.url','work/flam/westover-9/0997.png')
add(1129,'Flåmselvi','流水与片名','refs/flam/lundenrocks/p8.jpg','实景为教堂附近另一处河湾。看自然石滩、透底的水色和浪峰是否有重量。正片村屋位于更靠下游的 Haugen 桥附近。','Flåmselvi · 河床参照',8)
required=sorted({i['f'] for i in items if i['f']})
if not a.draft:
    for i in items:
        assert Path(i['rendered']).is_file(),i['rendered']
else:
    seq=json.load(open('film/finish/'+a.plan+'.json'))
    for i in items:
        if not i['f']:continue
        for lo,hi,source in seq:
            if lo<=i['f']<=hi:i['rendered']=source+'/%04d.png'%i['f']
        if not Path(i['rendered']).exists():raise FileNotFoundError(i['rendered'])
data=json.dumps(items,ensure_ascii=False).replace('</','<\\/')
template=Path(__file__).with_name('comparison-template.html').read_text()
out=Path('notes/实景对照.html' if not a.draft else 'notes/test-viewer.html')
out.write_text(template.replace('/*doc*/[]',data))
print(','.join(map(str,required)))
