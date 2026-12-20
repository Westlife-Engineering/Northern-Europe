"""Build a local comparison log over existing, independently stored study files."""
from . import W
from html import escape

files=[]
def link(path,text):
    files.append(path)
    return f'<a href="{path}">{escape(text)}</a>'

def clip(path,label):
    files.append(path)
    return f'<figure><video src="{path}" preload="none" loop muted controls></video><figcaption>{escape(label)}</figcaption></figure>'

def pairs(name,path,notes,group):
    first=True
    outputs=[]
    for i,(f,label) in enumerate(group):
        files.append(f)
        uid=f'{name}-{i}'
        val='checked' if first else ''
        first=False
        outputs.append(f'<input type="radio" name="{name}" {val} id="{uid}"><label for="{uid}">{escape(label)}</label><figure><a href="{f}"><img src="{f}" alt="{escape(label)}" loading="lazy" decoding="async"></a></figure>')
    return f'<section><h2>{escape(path)}</h2><p>{escape(notes)}</p><div class="strip">'+''.join(outputs)+'</div></section>'

def build():
    files.clear()
    out=['''<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Flåmsdalen · 机位校验与返工</title>
<style>
:root{color-scheme:dark;--bg:#10191b;--light:#e3e9df;--muted:#afbfb4;--accent:#bada9b}
body{font:16px/1.75 system-ui,sans-serif;margin:0 auto;padding:32px max(18px,4vw);max-width:1300px;background:var(--bg);color:var(--light)}
h1,h2{font-family:Georgia,"Noto Serif CJK SC",serif;font-weight:500;line-height:1.24;margin:.2em 0 .4em}
h1{font-size:clamp(2.1rem,5vw,4.4rem)}h2{font-size:clamp(1.45rem,2.7vw,2rem)}
h3,header>b{font-size:.93rem;letter-spacing:.13em;color:var(--accent)}
section{border-top:1px solid #354344;margin-top:40px;padding-top:25px}
a{color:var(--accent);text-underline-offset:4px}
p,figcaption{max-width:62em;color:var(--muted);margin-top:.3em}
figure{margin:0}figcaption{font-size:.93rem;padding:.4em 0}
img,video{display:block;max-width:100%;height:auto;max-height:88vh;margin:auto;object-fit:contain}
video{min-height:230px;background:#0a0e0e}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px}
.strip{display:flex;flex-wrap:wrap;gap:10px;align-items:center}
.strip input{position:absolute;opacity:0;pointer-events:none}
.strip label{font-size:.92rem;padding:.18em .8em;color:#ced9cc;border:1px solid #445454;border-radius:3px;cursor:pointer}
.strip input:checked+label{color:var(--bg);background:var(--accent);border-color:transparent}
.strip input:focus-visible+label{outline:3px solid #f7d899}
.strip figure{display:none;order:1;width:100%;margin-top:.3em}
.strip input:checked+label+figure{display:block}
@media(max-width:690px){.grid{grid-template-columns:1fr}}
</style><body><header><b>FLÅMSDALEN　·　BREKKEFOSSEN</b>
<h1>山谷与林间落水</h1><p>机位校验与返工记录　/　2026 年 12 月 20 日　/　本地查阅</p>
<p>实景照片用于校对空间和尺度。成片的山体、树冠与落水在三维场景中生成。下方为制作中的独立试片和校准视角。点击静帧可查看原尺寸，配对图左为实拍，右为渲染。实拍资料的权利归原作者。</p></header>''']
    out.append(pairs('final','沿铁路与河岸','整场景试渲为 3840 × 2160，16 次采样。列车和河岸的两帧早于最后一次高山雪斑着色修订。后续村庄、河道与光照以成片为准。',[
      ('westlock812/0812.png','第 812 帧　仰望山壁'),('westlock812/0737.png','第 737 帧　抬头'),
      ('lock880/0880.png','第 880 帧　山口'),('lock1200/1200.png','第 1200 帧　河岸')]))
    out.append(pairs('foss','从铁路望向 Brekkefossen','同机位检查主瀑的分流、三级岩台、左侧观景点与右侧崖带。诊断场景只保留必要房屋和地形，省略完整村道与花园。',[
      ('matches/west3-p5-pair.jpg','校准全景'),('matches/west3-p5-detail0.jpg','主瀑局部'),
      ('matches/west3-p5-detail2.jpg','左侧岩台'),('matches/west3-p5-detail1.jpg','右侧岩壁')]))
    out.append(pairs('west','从独立小树到顺岩缝聚生的灌木','第一版替换了零散树木，但灌木过扁。第二版调整冠形，第三版收紧陡坡上的生长范围、增加上台阶的风化纹理。三张对照图分别记录不同区域。',[
      ('west3-shelf.jpg','左侧实拍、旧版、修订版'),('west3-scarp.jpg','右侧实拍、旧版、修订版'),('west1-shelf.jpg','早期过扁的树冠')]))
    out.append('<section><h2>两种距离下的水流</h2><p>左侧固定机位检验风中喷雾，右侧较长焦距检验主瀑加速与破碎。均为 4K 画幅内原尺寸窗口，24 帧每秒，循环点会跳变。</p><div class="grid">')
    out.append(clip('v1-spray.mp4','41 毫米　24 帧　生产天气下的局部试渲'))
    out.append(clip('white4kc.mp4','52 毫米　48 帧　独立天光下的前期试渲'))
    out.append('</div><p>'+link('v1-spray.txt','喷雾与水流统计')+'　'+link('white4kc.txt','下落追踪')+'　'+link('white4kc-motion.png','四组时空剖面')+'</p></section>')
    out.append(pairs('mist','压低喷雾区的颗粒','透明追踪最少次数从 0 调至 8。减小左侧喷雾面积，让雾气从岩台向外扩散，并在右侧补入较轻的湿雾。',[
      ('mist-bounces.jpg','透明追踪 0、4、8 次'),('mist-shape.jpg','形状修订前后'),('drift-motion.jpg','第 650、659、669 帧')]))
    out.append(pairs('train','回望上游的层层山脊','采用 28 个天际线参照点拟合约 72 毫米的静态校准机位。列车镜头使用较宽的 62 毫米取景，实拍与渲染存在天气、树种和融雪量差异。',[
      ('matches/v1-train-pair.jpg','实拍与校准机位'),('matches/v1-train-detail0.jpg','山脊局部'),
      ('matches/v1-train-detail1.jpg','上游沟壑'),('ridge6.jpg','陡壁细分前后'),('v1-snow.jpg','雪斑实验，采用中图')]))
    out.append(pairs('angles','反向与侧向校核','早期版本换用步道、山腰、峡湾和牧坡视角核对空间关系。部分机位只能估计，反拍诊断使用简化海面。',[(f'matches/gps4-{v}-pair.jpg',label) for v,label in [('walk','仰望'),('ledge','侧看'),('overlook','高处俯视'),('reverse','峡湾反拍'),('line','铁路方向'),('hay','牧坡方向')]]))
    out.append('<section><h2>复建及检查</h2><p>'+'　'.join([link(path,title) for path,title in [
        ('../../film/valley/README.md','复建与许可'),('v1-replay.log','静态地形复建'),('v1-topology.txt','网格接缝'),('v1-register-train.txt','山口机位拟合'),
        ('v1-scrub.txt','植被色块检验'),('v1-foliage.txt','坡林风动检验')]])+'</p></section></body></html>')
    missing=[p for p in files if not (W/p).is_file()]
    if missing:raise FileNotFoundError(missing)
    (W/'index.html').write_text('\n'.join(out),encoding='utf-8')
    print('Verified',len(files),'relative media and report paths.')
if __name__=='__main__':build()
