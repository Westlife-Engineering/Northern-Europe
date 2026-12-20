# Flåmsdalen 与 Brekkefossen

这里生成山体、坡地植被和 Brekkeelvi 的分段跌水。院落、村道、谷底和天空由 `film/flam` 单独生成。对照照片和录像不参与任何材质采样、投影或合成。

## 本地复建

从工程根目录启动 Bash。首次复建只需读取已存的地图、地形瓦片和岩石材质。若缺少瓦片，先将 `py312 film/valley/dtm.py list` 和 `py312 -m film.valley.summit list` 的输出传给 `xargs -r -n 2 -P 2 ref-web auto`。岩石纹理的下载地址与文件名保存在 `refs/valley/ph/list`。

```bash
source tools/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
mkdir -p work/valley
py312 film/valley/dtm.py
py312 -m film.valley.summit
test -s work/flam/map.json || py312 film/flam/survey.py
py312 -m film.valley.openings
py312 -m film.valley.cache
```

`cache.py` 生成可丢弃的网格缓存，按源文件修改时间失效。若复制工程后时间戳改变，重跑上述流程即可。高程查询和地形脚本用相同的双三角插值。谷底原点在 ETRS89 / UTM 32N（EPSG 25832）E397300 N6747600，X 朝东、Y 朝北、Z 为地形高程，单位米。中心的 1537×1537 浮点数组 `work/valley/near.npy` 覆盖 ±1536 米，每格 2 米，第 0 行在南侧。外域 `far.npy` 同样大小，覆盖 ±12288 米，每格 16 米。地形半径 1440–1536 米处渐变到外域。外域内额外以 4 米间隔采样顶峰一带，`work/valley/summit.npy` 覆盖 X −64..3552 米，Y −8832..−5216 米的高山沟壑，程序里的 `terrain.surface` 会混合这片数据，`height` 仍返回外域 16 米网格值。几何网格从 2 米逐级降到 64 米，陡崖增加三角形，并用交错的节理、岩脉和顺坡位移打破台阶。首轮 Copernicus 30 米轮廓预检脚本 `elevation.py` 不参与成片。

在 Python 中调用 `film.valley.height(x,y)` 查询重采样后的高程。支持标量和可广播的 NumPy 数组。中心 ±800 米、海拔 66 米以内不作岩石位移，原采样网格的每个正方形用西南到东北的对角线剖分。自定义泉源、瀑布台阶、侵蚀刻痕、抛石和周边村庄的整平不体现在查询值中。不可用此数据导航或推断工程高程。调用 `film.valley.build(quality='final', mask=None, trees=True, tree_mask=None, water=True, view=None)` 需要 Blender。`mask` 和 `tree_mask` 均为接受 x、y、z 数组的布尔函数，返回真时分别移除地表或坡树。`tree_mask` 缺省时使用 `mask`。可选的 `view=(x,y,dx,dy,水平视角度数)` 只影响远林。整段镜头共享同一组剔除参数，保留 235 米以内、画外 18° 和侧面 92 米余量，避免移动中跳变与近场阴影缺失。

## 独立校片

用 `nvidia-smi` 确认拟用显卡空闲。下例在 3 号卡运行。按实际空闲情况替换编号，逐个执行。工具脚本从本树加载 Blender 并禁用自动执行。每个网格有一个相机与阴影不可见、在地下的小副本，目的是让 Cycles 在运动水体的帧间复用静态山体的 BVH。

```bash
nvidia-smi
CUDA_VISIBLE_DEVICES=3 MATCH=p5 WIDTH=3840 SPP=24 ACTUAL=1 SHOT=inspect tools/render.sh -t 4 -P film/valley/match.py
py312 -m film.valley.compare p5 inspect
py312 -m film.valley.register
py312 -m film.valley.ridge
py312 -m film.valley.align
py312 -m film.valley.meshcheck
py312 -m film.valley.replay
```

`ACTUAL=1` 需要 `film/flam` 的云图和天气准备完成，省略后改用固定天光。只校准山体、主体房屋、天光和空气透视。独立场景不带完整的村道、草地、河道或全部建筑。反拍时加一片标高 0.15 米的简化水面，用于检查峡湾相对高度。完整镜位应运行 `film/flam/main.py`。

`MATCH` 的可选值如下。实拍和渲染的配对图统一存至 `work/valley/matches`。用于投影校正的角度和焦距均为估计值。部分实拍有手工地理标签，另有全景裁切、季节或水量差异。

| 编号 | 检查内容 | 工程中的实拍索引 |
|---|---|---|
| p5 | 铁路一侧朝西，红房子、幼儿园、瀑布台阶与裸岩 | Fjord Tours，`refs/flam/houses/list` 第 5 行 |
| walk | 步道仰看左侧岩台、Y 形分流与湿岩 | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Brekkefossen_Fl%C3%A5msdalen_01.jpg)，`refs/img/br-04.jpg` |
| overlook | 高处横向全景，瀑布、谷底与峡湾 | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:2018_Brekkefossen_overlooks_Fl%C3%A5m.jpg)，`refs/img/br-01.jpg` |
| ledge、reverse | 近侧面与回望村庄，检查主瀑落差及两岸山形 | `refs/flam/footpath/00-000017-1234-Brekkfossen_4961.jpg`、`0020-1258-Flam-Village_0669.jpg` |
| line | 朝南，铁路和两侧山脊遮挡关系 | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Fl%C3%A5msdalen.jpg)，`refs/img/valley-00.jpg` |
| train | 谷口山脊雪线，拟合约 72 毫米焦距，诊断时移去镜头 155 米内坡木 | `refs/flam/meadow2/p5.jpg`，链接见同目录 `list` 第 5 行 |
| hay | 高处朝南，从牧草坡看上游雪脉 | [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Fields_-_Flam,_Norway_-_panoramio.jpg)，`refs/valley/mnt14.jpg` |

本地连续机位参考含 [Flåm 至 Myrdal 列车前视](https://www.bilibili.com/video/BV1kT411T7QZ/) 在站前、转弯及 Lunden 一带的播放截帧。记录在 `work/valley/rail.log`、`refs/valley/rail*.png` 和 `work/valley/track.jpg`。其它交叉对照索引在 `refs/valley/research.txt`、`angles.txt`、`south.txt`、`refs/candidates.json`。实拍对照仅保留在本地，权利归原作者。

## 进入成片的外部数据

- 地形出自 © Kartverket [Terrengmodellar DTM](https://www.kartverket.no/api-og-data/terrengdata)，通过 [Mapterhorn](https://mapterhorn.com/attribution/) 获取，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。详见 [Mapterhorn 挪威地形元数据](https://github.com/mapterhorn/mapterhorn/blob/main/source-catalog/no/metadata.json) 与本地 `refs/valley/attr` 的 `no` 条目。元数据中的 2025 为采集方获取数据的年份。以 z15、z14 与 z12 的 512 像素 Terrarium WebP 解码后重投影、插值、局部重刻和着色，未直接使用原始点云。
- 草地和农田边界来自 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，经 OpenFreeMap 图层与本地 `film/flam/survey.py` 提取，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。在边界附近加入林缘扰动，观景台草甸、溪岸和瀑布旁空隙以实景额外校正。
- 岩壁裂隙取自 Poly Haven 的 [Marble Cliff 02](https://polyhaven.com/a/marble_cliff_02)、[Marble Cliff 03](https://polyhaven.com/a/marble_cliff_03)（Amal Kumar）和 [Mossy Rock](https://polyhaven.com/a/mossy_rock)（Rob Tuytel），均为 [CC0](https://polyhaven.com/license)。对应的 1K 漫反射 JPG 存在 `refs/valley/ph/`。取灰阶明度，在局部旋转的三向投影中混合，颜色和地形另行生成。纹理名不代表当地地质鉴定。
- 坡树、岩块、落水几何与运动在工程中生成。瀑布匹配各级岩台后以分段抛物线、行进相位、形态键和材质扰动表现湍流，雾用贴近撞击位置的多层曲面近似。局部叶冠用分枝、叶簇和分组实例表现，主摆沿水平向量 (0.87, 0.49) 以约 3 米/秒传播，枝尖有独立的 0.70 Hz 颤动。遥远树冠没有逐叶运动。诊断可设置 `VALLEY_SWAY=0` 停止坡林风动，1 只含主摆，2 是默认状态，3 只含枝尖。

## 试片与返工记录

[本地对照页](../../work/valley/index.html) 依次展示整场试渲、近景机位、返工前后、瀑布连续窗口、山口轮廓和反向实景。可直接用浏览器打开。工作目录内留有早期返工样本，当前代码只生成修订后的版本。对照页生成器只读取相对路径，需要保留本机这些样本。以下文件名均相对于 `work/valley/`。

- **山形与地面。** 最早粗网格在南向天际线和陡崖产生直缝、长三角形。将相邻环外缘的奇数顶点回并到偶数顶点，并让同一条边两侧的细分决策一致。最内层保持 2 米谷底交界，沿海拔台阶细分岩面，南向头壁另行重采样。以 17:07 UTC 的未挖除谷底版本检查，六环内非流形边与相邻环不匹配顶点数均为 0。对照 `v1-topology.txt`。另在本地临时目录从瓦片和土地利用数据重新计算，四个栅格及预览、精制共十个不同半径组合的网格坐标、三角形、顶点色和裸岩掩码逐元素相等。对照 `v1-replay.log`。这项检查不涉及其它模块在谷底盖上的河岸、路面等独立几何。
- **岩壁与林带。** 早期竖向裂纹过重，后改为倾斜层理、两组交错节理、局部剥蚀和真实几何突岩。约 6 公里外的沟谷边缘经细分后减少了大块三角面，向阳面与谷阴中的林带改变亮度。下缘用真实表面三角形上的矮植被补缝。看 `ridge6.jpg`、`shoulder6.jpg`、`cliff4.jpg`。近处海拔 35 米以下的谷底过渡带由 `film/flam` 处理。
- **雪脉与视点。** 先移去较低山肩上过大的白色雪片，再根据海拔、坡度、凹地、遮蔽和脊线方向留下斑状积雪。图 `v1-snow.jpg` 从上到下为原方案、所选方案、更强扰动。用实拍上手工读取的 28 个轮廓点校正朝向和焦距，3840 像素宽度下的山脊纵向中位绝对误差约从 40.1 缩至 6.6 像素。只校正静态视角，实拍中的镜头裁切、侧倾和前景叶片遮挡均有不确定性。对照 `v1-register-train.txt` 与 `matches/v1-train-pair.jpg`。片中列车机位为较宽的 62 毫米。
- **观景台与右壁。** 第 737 帧起能看见瀑布左侧的浅色台地。初稿中灌木孤立、间距相近。按地表三角形选点，改为贴近岩缝生长的矮灌群。第一轮过扁，第二轮枝叶密，第三轮收紧坡度范围、加深风化面与褐色岩层。对照 `west3-shelf.jpg`、`west3-scarp.jpg` 和 `matches/west3-p5-pair.jpg`。同机位上方裸岩小窗经绿色阈值检测，绿色像素从约 6.6% 降至 2.3%，实拍约为 2.3%。下侧沟缝从 42.0% 变为 45.1%，实拍约 46.0%。右侧崖带局部绿像素依然多于实拍，约 32.5% 对 10.9%。这些颜色计数会受天空、岩色和曝光干扰，不能当作植被覆盖率。
- **跌水与喷雾。** 从前期 `p5a`、`p5b` 到 `act1-p5` 至 `act4-p5`，核对 Y 形分流、主瀑与左侧细流的宽度、岩台位置和分级撞击。采用沿程时钟、行进形态键和分层的抛射水丝。`white4kc.mp4` 为早期独立天光下的 52 毫米试验，`white4kc-motion.png` 上方是主瀑与底段，下方是左侧支流与静止区。48 帧局部光流的平均向下分量约为主瀑 1.23、底部 1.97、细流 0.84 像素每帧。属于画面运动量，不能换算成实测水流速度。
- **透明追踪。** 第 650 帧是西向诊断镜位。瀑布左下方可见喷雾颗粒。保持几何与 12 次采样一致，最小透明追踪次数由 0 提至 8，静态窗口中高频亮度残差标准差从 6.48 降为 2.44。试验见 `mist-bounces.jpg`、`v1-spray.txt`。采用 8 次，接着缩小左侧雾区、补入偏右侧的撞击雾、按东北方向平移雾中细节。图 `mist-shape.jpg` 上为调整前，下为调整后。`v1-spray.mp4` 为按 3840 × 2160、41 毫米机位渲染的 660 × 848 原尺寸局部，24 帧，主瀑与支流的下移分量分别约 1.07 和 0.61 像素每帧。
- **坡林风动。** 同一组枝叶的 12 帧局部测试在禁用、主摆、主摆加枝尖三种状态下分别耗时约 0.97、1.61、1.84 秒每帧。显存每秒采样峰值均 1681 MiB，参见 `v1-foliage.txt`。早期整场 1344 × 756 的第 796、798、800 帧试渲，去掉首帧，静态与完整风动平均 15.28 与 15.72 秒，采样峰值均 4137 MiB。日志在 `breeze0.log`、`breeze2.log` 及同名 `.vram`。这是当时场景的局部开销对比。
- **全场复查。** `westlock812/0737.png` 和 `0812.png` 为西坡定稿后的 4K 整场试渲。`lock880/0880.png`、`lock1200/1200.png` 已修正谷底亮色锯齿带，时间早于高山局部雪边的最后一次调整。全部为制作阶段的检验图，片中河流、前景植物、房屋细节、天气和调色可继续变化。反向视角 `matches/gps4-*-pair.jpg` 用于检查轮廓和遮挡，未按镜头外的峡湾全域精修。

## 重做连续画质检查

在根目录恢复环境，确认指定卡空闲。试验可中断，脚本复用同名目录已有完整 PNG。更换实验参数时使用新的 `SHOT` 名和匹配的路径。以下示例只操作独立诊断目录。

```bash
source tools/env.sh
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
nvidia-smi
CUDA_VISIBLE_DEVICES=3 ACTUAL=1 FRAME=812 MATCH=p5 SHOT=check-p5 WIDTH=3840 SPP=20 tools/render.sh -t 4 -P film/valley/match.py
py312 -m film.valley.compare p5 check-p5
py312 -m film.valley.crosscheck check-p5
py312 -m film.valley.scrubcheck check-p5
CUDA_VISIBLE_DEVICES=3 ACTUAL=1 FRAME=880 MATCH=train SHOT=check-train WIDTH=3840 SPP=20 tools/render.sh -t 4 -P film/valley/match.py
py312 -m film.valley.compare train check-train

CUDA_VISIBLE_DEVICES=3 SHOT=check-spray MIN_TRANSPARENT=8 SPP=12 N=24 tools/render.sh -t 4 -P film/valley/mistproof.py
py312 -m film.valley.mistcheck check-spray
ffmpeg -v error -threads 2 -framerate 24 -start_number 650 -i work/valley/check-spray/%04d.png -c:v libx264 -threads 2 -crf 13 -pix_fmt yuv420p -y work/valley/check-spray.mp4

CUDA_VISIBLE_DEVICES=3 TREES=1 WATER=1 WIDTH=3840 SPP=22 QUALITY=final CROP=.398,.575,.618,.988 SEQ=712,759 SECTOR=142,228,-700,-3,39 SHOT=check-flow VIEW=7 tools/render.sh -t 4 -P film/valley/proof.py
py312 -m film.valley.movement check-flow
py312 -m film.valley.transit check-flow
ffmpeg -v error -threads 2 -framerate 24 -start_number 712 -i work/valley/check-flow/%04d.png -vf 'pad=ceil(iw/2)*2:ceil(ih/2)*2' -c:v libx264 -threads 2 -crf 14 -pix_fmt yuv420p -y work/valley/check-flow.mp4
```

已有样本齐全时，可运行 `py312 -m film.valley.evidence` 重新生成本地对照页。第一幕独立审片意见另见 `work/valley/review-west10.md`。本页不包含私人原片片段。

## 首剪后西坡返修

红屋后方的窄坡和 Brekkefossen 下缘以 Fjord Tours 的 [Flåmsbana 西向照片](../../refs/flam/houses/p5.jpg) 作位置和色调对照。原地址见 [第 5 行](../../refs/flam/houses/list)，著作权归原权利人，未取得再分发许可。本地对照页使用其缩略图，渲染时未加载此照片。

- [同机位三图](../../work/valley/second/w2e-650.jpg) 由上至下为实拍、旧版预览、返修 E 版。F650 是对照镜位，正片 F650 仍属河流段。视点在本地坐标 (141.05, 233.46, 14.86)，焦距 41 毫米。实拍按 16∶9 居中裁切。左下林区颜色更接近实拍，右上岩壁明暗和树冠细节仍有偏差。两次试渲所用的植被密度和采样数不同。
- A 版林地开口被灌木遮住，B 版收回草坡边界并加入五种不同的多干桦树。C 版右上崖面分层过密，D 版采用更少、更薄的石片，局部恢复黄绿草斑。E 版在三块向上的岩面补入高低不同的树冠，遮住白水下缘，向右连接阴湿的林带。[D、E 并排](../../work/valley/second/bank-w2e.png) 使用相同的 1792 像素宽度、14 次采样和完整林地密度。
- 改动位于 west.py、forest.py、blend.py。岩台和幼树直接锚在已位移的三角面上，使用原地形缓存。首版与本次版本在局部区域外的 608,212 个树木实例逐值相同，见 [范围复核](../../work/valley/second/bounds-e.txt)。另对列车和片尾的起止镜位做了投影排查，未见新树或改色坡面进入画框。
- 本轮首剪的瀑布与近河独审意见另见 [cut0-west.md](../../notes/cut0-west.md)。

从工程根目录复验。先核查设备占用，将示例的 4 换成闲置卡。输出选新目录可保留旧样本。

```bash
source tools/env.sh
nvidia-smi
CUDA_VISIBLE_DEVICES=4 OPENBLAS_NUM_THREADS=1 tools/render.sh -t 4 -P film/flam/main.py -- --frames 650,815,740 --width 1792 --samples 14 --quality final --out work/valley/recheck
py312 work/valley/second/panels.py Photo w2v1 recheck
py312 work/valley/second/quiet.py recheck
CUDA_VISIBLE_DEVICES=4 OPENBLAS_NUM_THREADS=1 tools/render.sh -t 4 -P work/valley/second/full.py -- --frames 815,816,817,818 --width 3840 --samples 14 --quality final --out work/valley/recheck-full
```

[合入后连续四帧](../../work/valley/second/w2full-frames.png) 依次为 F815、816、817、818，从 4K 镜头的 2031 × 937 区域截取，未缩放。以左下岩台为运动参照，三组邻帧中，新树冠纵向残差绝对值约 0.06–0.10 像素，主瀑取样区相对向下约 0.48–0.55 像素。仅表明该局部的遮挡与水流方向稳定，仍需随长片复核。见 [光流测量](../../work/valley/second/w2full-motion.txt)。可用 `py312 work/valley/second/verify.py recheck-full` 对新窗口复测。
