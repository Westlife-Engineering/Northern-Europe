# Vøringsfossen · 从 Fossli 探看双瀑

这是全片的前 528 帧。水柱、飞沫、泡沫和水雾的求解与证据见 [双瀑制作记录](../falls/README.md)。峡谷、草木、步道、两端河道、日光和摄影机在本目录生成。所有可见景物使用 Blender 的三维几何或程序着色。在本地提取的实拍帧、卫星图和照片只供考证，渲染脚本不读取它们。

## 镜头

镜头以 24 帧每秒拍摄，16∶9 全幅。帧号从 1 开始，起止帧均包含在内。

| 帧段 | 时间 | 动作 |
|---|---|---|
| 1–174 | 0–7.25 秒 | 高原步道与树丛，踏入平台，视线越过湿栏向下探 |
| 175–348 | 7.25–14.5 秒 | 49 毫米镜头沿瀑口的白水转向落潭处 |
| 349–528 | 14.5–22 秒 | 先交代两瀑之间的深潭和剥落岩面，再从 25.2 毫米逐渐放宽到 15.24 毫米，看向 Måbødalen |

相机位置、偏航、俯仰和焦距在 `scene.shot` 中统一计算。行走时加入逐渐停止的垂直起伏与左右重心偏移，最后的机位比栏杆外缘前伸约 13 厘米，模拟身体靠向扶手。相机起点比平台高 1.72 米，停稳后降低约 20 厘米。个别机位向实拍视线做了调整。运动模糊的相机快门为每帧的 0.245，在首尾帧和切点两侧关闭，避免积分跨过镜头。

## 复拍

本版用 `master06` 复拍，沿用 `master04` 的相机和地形，配合第 39 轮双瀑。首轮 4K 独立保存在 `master02`（首镜）和 `master01`（后两镜），首轮第三镜的焦距为 22.2 至 16.4 毫米。需要复查那一轮时请更换驱动路径和输出目录。以下为第二轮命令。

在工作树根目录操作。先用 `nvidia-smi` 检查空闲卡，用实际可用卡号替换示例中的 0。两个章节可以各自分块，只用同一个输出目录时务必避免帧号交叠。不要让两个进程占用同一张卡。

```bash
source tools/env.sh
nvidia-smi
export CUDA_VISIBLE_DEVICES=0 FOSS_GPU_DENOISE=1
DRIVER=work/foss/archive/master06/film/foss/main.py
tools/render.sh -t 4 -P "$DRIVER" -- --start 1 --end 174 --width 3840 --samples 28 --shutter .245 --out work/foss/reprint --resume
tools/render.sh -t 4 -P "$DRIVER" -- --start 175 --end 528 --width 3840 --samples 28 --shutter .245 --out work/foss/reprint --resume
```

`--resume` 会跳过已有的 4 位数 PNG，临时文件以 `.part.png` 结尾。脚本还有 `--frames 1 48 110`、`--step 3`、`--crop LEFT TOP RIGHT BOTTOM` 等参数。裁切坐标以原分辨率左上角为原点。请将裁切、预览、不同版本分别输出到新的目录，避免续渲误用旧帧。`--survey` 把帧号当作 [检查机位](survey.py) 索引，使用固定镜头。以下为检查用机位的示例。

```bash
tools/render.sh -t 4 -P work/foss/archive/master06/film/foss/main.py -- --survey --frames 1 3 4 7 9 10 22 24 27 30 35 36 37 38 --width 1120 --samples 8 --out work/foss/inspection
```

快照中含脚本、纹理和已建好的地形网格。每次运行由驱动脚本重建 Blender 场景，无需录制好的相机图像或外部流体缓存。先解析调用者给出的输出路径，再切换到快照内寻找依赖。可用 `(cd work/foss/archive/master06 && sha256sum -c manifest.sha256)` 核对文件。首镜包含风动的花草、栏杆露珠和近景岩块。后两镜只需远景植被。按上述拆段复拍可避免生成落在视野外的近景。

## 从测高资料重建

在当前工程中，原始地形和所需材质已放在 `refs/`。以下命令可在不联网的情况下重建网格缓存，覆盖的是 `work/foss` 顶层的同名缓存，已经冻结的快照保持原样。先加载项目环境，按序运行各烘焙步骤，每项都在独立 Python 进程执行，以保持随机种子和输出顺序稳定。

```bash
source tools/env.sh
bash film/foss/rebuild.sh
bash film/foss/snapshot.sh my_revision
```

如只缺少 Kartverket 高程瓦片或表面贴图，分别运行 `bash film/foss/fetch.sh` 与 `bash film/foss/materials.sh`。远山使用 `refs/dem60` 这份 [Copernicus 30 米高程瓦片](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N60_00_E007_00_DEM/Copernicus_DSM_COG_10_N60_00_E007_00_DEM.tif)。其 SHA-256 为 `c944705ce545f2ab1da4ca304f4e174b00c45ea239c0fe6a8cd775c08979a86f`。若需重新下载，应保存原文件并核验版本。使用原有快照复拍时不需要上述原始测高数据。

1. `prepare.py`、`relief.py` 和 `shape.py` 解码 Terrarium 高程。局部原点对应 EPSG 3857 的 (807230, 8495505)，以 462 米高程为零面。X 向北，Y 向西，Z 向上。投影平面距离按北纬 60.4278 度的余弦还原成米。近区采用 15 级瓦片，中区采用 14 级瓦片，最远处渐变到 Copernicus 数据。网格在河谷中段最细约 0.30 × 0.32 米，密于原始测量采样。这些细部来自补模与位移，不代表更高的测量精度。
2. `strata.py` 为两侧剖面建立倾斜节理和风化边缘。`bjoreio.py` 用不对称断面、碎石浅滩和湿草岸修整河槽。水材质的平流坐标来自沿河积分的行程时间，配合 28 处浅石的迎水抬升、两股尾流和横向石坎。水流速度是观察估计。主瀑唇口落差按 138 米布置，副瀑另有高处起始段，几何参数见 `placement.py` 及 [水束脚本](../falls/flow.py)。
3. `routes.py` 和 `ledge.py` 处理道路、停车区和栈桥接岸，`deck.py` 和 `crossings.py` 生成踏步桥、斜撑、旧拱桥、远屋、汽车、平台、护网和手扶管。踏步和手扶管沿弧长排列，入口与步道以有连续切线的曲线相接。建筑、停车位置、桥梁几何为远景拟合，栏杆高度按 1.16 米构造。
4. `crags.py` 使用随机破裂面裁切和细分石块，细化主瀑的分流岩块、崖脚堆积和河床。`forest.py` 按坡度、海拔、距水面距离和不同尺度的成林概率散布树冠与灌草。白水周围另取真实网格坐标的最近邻，约束树冠范围。`garden.py` 生成镜头近处的桦木、灌木、折叶草、穗和柳兰。近景叶片有分枝和弯折的叶缘，柳兰沿花茎螺旋排列。
5. `main.py` 建立 Cycles 场景。每帧按相机、风、河流、云层和两道瀑布的时间统一更新。`botany.py` 使用几何节点实例化树冠，前景根部固定，枝尖和草梢受相位错开的风扰动。远山树冠不作逐叶风动。`nodes.py` 的漫射天光、低云、山坡云影和随距离变色的空气透视是近似光照模型。透明射线允许 96 次穿透。AgX 使用 Medium High Contrast，曝光 +0.31，1920 像素及以上输出 RGB 16 位 PNG。GPU 降噪选项只作用于当前 Blender 进程。

## 资料和许可

- 测高资料署名见 [NOTICE.txt](NOTICE.txt)，请与相应成果一同保留。挪威境内近、中景采用 [Kartverket DTM](https://www.kartverket.no/api-og-data/terrengdata) 经 [Mapterhorn](https://mapterhorn.com/) 分发的 1 米源数据，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。来源目录在 `refs/valley/attr` 的 `no` 条目。2025 是分发方所记的取数年，数据经过裁切、重采样、混合和手工修改。地形外圈使用 [Copernicus GLO-30](https://registry.opendata.aws/copernicus-dem/)，已修改。[官方说明](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) 的本地副本为 `refs/foss/copernicus.html`。
- [Poly Haven CC0](https://polyhaven.com/license) 材质按作者归组。Rob Tuytel 的 `aerial_rocks_02`、`aerial_grass_rock`、`mossy_rock`，Amal Kumar 的 `marble_cliff_06`、`dark_rock_02`、`brushed_concrete_03`，Dimitrios Savva 的 `gray_rocks`、`rock_face_04`、`concrete_floor_worn_02`。使用 2K 漫反射图，另用 `aerial_rocks_02` 和 `marble_cliff_06` 的 2K 高度图改变实际岩面起伏。原始清单和许可副本为 `refs/foss/textures`、`refs/foss/license.html`。下载脚本中的其它材质用于选型。
- `private/voringsfossen.mp4` 仅用于本地对照。着重检查了步道起点、20–45 秒内主瀑与右侧岩槽的位置、两岸不同的颜色、裸砾岸宽度和 49–52 秒的远坡轮廓。用 `bash film/foss/reference.sh` 从 HLG 转换成 SDR 对照帧。每秒取一帧，标签按所在秒标示。未将实拍帧导入 Blender。
- [挪威景观公路](https://www.nasjonaleturistveger.no/en/routes/hardangervidda/voringsfossen/) 的 Norfilm 航拍与景观桥照片、[双瀑照片](https://commons.wikimedia.org/wiki/Category:V%C3%B8ringsfossen_and_Tysvikjofossen)、[桥和平台照片](https://commons.wikimedia.org/wiki/Category:V%C3%B8ringsfossen_bridges) 用于核对朝向、桥墩和反向遮蔽。原链接在 `refs/candidates.json`，主要查看了 `scenic`、`platform` 系列和 `double-00/02/07` 正反视角。
- 路线以 [景区图](https://hardangerfjord.fra1.digitaloceanspaces.com/Voringsfossen-area-map-download.pdf) 和 Esri 的 World Imagery、World Topographic Map 浏览底图交叉检查。本地为 `refs/foss.pdf`、`refs/foss/sat.jpg`、`sat2.jpg`、`topo.jpg`。没有把底图作表面材质。
- 补看 [Fjord Norway 连续片](https://www.mynewsdesk.com/fjord-norway/videos/11-voeringsfossen-dot-mp4-119547) 从瀑口到栏杆的约 33 秒画面，以及 [Pål Sundsøy 航拍](https://www.airvuz.com/video/V%C3%B8ringsfossen---Spectacular-waterfall-in-Norway-4K?id=596d2560384b8e2880e62eba) 的近正射和反向岩台位置。本地参考在 `work/foss/visit1.jpg` 与 `work/falls/air-05.png`、`air-10.png`、`air-35.png`。参考照片、航拍、地图和视频的权利属于各原权利人，仅供本地研究。公开发布前应剔除这些参考文件、实拍对照帧和私人素材。

## 试片与关键返工

本节记录首次全片 4K 渲染前的轮次。证据目录以 `work/foss/` 为根，文件夹名是制作时的版本，部分中间版本只留下代表帧。水体组版本另计。正式试拍时使用其第 25 轮。

| 部位或时段 | 检查与改动 | 本地证据 |
|---|---|---|
| 全段空间关系 | 从台地、谷底、上游和正上方复核。调整侧瀑岩槽、贴岩的阶梯桥、旧拱桥、观景台后缘和下游断面 | `survey08/0001–0015.png`，`survey10/0022–0026.png`，`survey11/0027–0032.png` |
| 第 1–38 帧 | 初版正对急弯，步道和栏杆在画面中横交。检查俯视与反向，确认路面实际可通行。把行走起点退到平台入口，重排弯道切线、支持柱及路缘，添加突石、湿花穗与圆形端盖 | `survey17/0035–0038.png`，`compare/entry-v21.mp4`，`compare/verge-native.png` |
| 第 39–124 帧 | 调整前进速度、山坡树冠疏密、车道、入口和远处云影。格网过近时出现视觉振动，采用景深及 0.245 快门复核 | `compare/walk-v08-24fps.mp4`，`compare/rail-v22.mp4`，`v22uhd28/0076.png` 和 `0110.png` |
| 第 174–186 帧 | 保留从俯视到瀑口的切点。磨圆并部分压低露石，由水体组按实测网格修正流线、尾流与破浪。重查高程插值和冠幅，剔除伸入白水的绿叶 | `compare/cut-v10.mp4`，`compare/shot2-v22.mp4`，`compare/crown-native.png` |
| 第 260–348 帧 | 潭边暗弧和右支固定放射纹由水体组修正，联渲增加透明射线穿透次数 | `v20uhd28/0348.png`，`../falls/compare/boards/fix-centre-small.jpg` |
| 第 349–528 帧 | 较早的全景和第一镜太近，改为从偏右近景向上放宽。增加受阻浅滩、碎石扇和湿草洲，调整河弯水色，露出新鲜岩面，令细瀑在岩缝之间隐现 | `compare/shot3-v22.mp4`，`v20uhd28/0349.png`、`0390.png`、`0451.png` 和 `v22uhd28/0528.png` |

- 全段预览 `work/cuts/west-v10.mp4` 为 24 fps 的 528 帧连续试片。独立初审和入口复查见 `work/valley/review-west10.md`。之后保留切点，按重点时段复看，每组短片的时间范围见下述命令。
- 近似同视角并排图为 `compare/first-*.jpg`、`compare/rev13-*.jpg`、`compare/rev23-*.jpg`。最后一组覆盖 13 个位置，按画面左上角的实拍秒数寻找相应观察方向。第 175、263、343 帧仅裁切参考片的局部。图中标出实际试拍版本、帧号及宽度，不把中期试片当作最终母版。入场路线、镜头俯角和高度感有主动取舍。
- GPU 与 CPU 降噪在固定场景上的差值见 `compare/cpu-gpu.txt`。12 与 20 样本的局部差值见 `compare/12-20.txt`。正式样张按更高的 28 样本试拍，RTX 2080 Ti 的第 1、20、48 帧分别约 36、38、35 秒，前两次近景拍摄中第 110 和 121 帧约 49 和 53 秒。主瀑和双瀑约 51–59 秒，另需首次建立场景约 8–9 秒。试机显存峰值约 4.3 GiB，常驻内存峰值约 5.7 GiB。见 `perf*` 与 `logv*uhd28`。并行批量渲染时段有显著波动。
- 仍可改进的部分见 `work/review/entry220.jpg` 和 `work/review/lip220.jpg`。前景草根的粗细和分枝欠变化，个别叶片缺少可见连接，路缘石板缝和裸土略硬。瀑口灌木有近似的团状轮廓，局部飞沫大小偏齐。对照实景，起点更多展示了步道，阴云下的高原较明亮，右岸湿草洲及雾团的覆盖范围也有差异。整段模拟没有使用现场实测流量。画外山体为粗略地形，停车区和旧路外侧只保留了影响远景的部分，不含整座酒店和道路网。

以下命令按已有试拍图重新生成本地短片、接触表、运动统计和并排图。四段短片对应 1–36、102–124、162–186 和 338–357 帧。运动统计不跨缺帧或切点，光流值单位为缩览图上的像素。需要复核正式序列时，给 `compare.py` 的 `--from` 传入正式图片目录的绝对路径并另取名称。

```bash
source tools/env.sh
bash film/foss/reference.sh
bash film/foss/review.sh
```

## 第二轮步道重建

首轮 4K 入口在原尺寸下能看见脱开的柳兰叶尖和稀疏的直杆。原片起始转身的 13 秒按每秒 4 帧重新观察，见 `work/foss/verge/scout000.jpg` 至 `scout051.jpg`。岔路、右侧条石、积水和白色路标取自这些画面，机位和时长保留原剪辑。细节参考了 [Stålbygg](https://stalbygg.stalforbund.no/arkitektur/balanseovelser-langs-juvkanten/)、[Betongtavlen](https://betongtavlen.no/portfolio-items/voringsfossen-nasjonal-turistvei-hardangervidda/)、[Arkitektur](https://www.arkitektur.no/aktuelt/landskap/legger-voeringsfossen-bak-seg/) 和 [Consolvo](https://www.consolvo.no/voringsfossen/) 的平台、踏步、护网、山地桦木和鲜苔照片。本地索引在 `refs/foss/verge/pages.txt` 和 `images.txt`。仅用于研究，图片版权属各原作者。手扶管、立柱和护网根据多个观景设施综合拟合，接头尺寸没有现场测量。

新增 [Poly Haven CC0](https://polyhaven.com/license) 素材包括 Rob Tuytel 的 `brown_mud_rocks_01`、`grass_path_3`、`rock_08`、`bark_brown_02`，Amal Kumar 的 `sparse_grass`、`rock_surface`、`marble_rock_02`，Charlotte Baglioni 的 `gravel_floor_03`、`anti_slip_concrete`，eye-candy.xyz 的 `mud_forest` 和 Rico Cilliers 的 `lichen_rock`。使用 2K 漫反射贴图。位移表面为 `brown_mud_rocks_01`、`rock_surface` 和 `rock_08`。已有工程可离线重建。若需补齐材质，依次运行 `bash film/foss/materials.sh` 与 `bash film/foss/verge-materials.sh`。

- `shoulder.py` 生成有沟痕的碎石土路、低于路面的雨水、单块破损条石和独立砾石。最细网格约 15 × 13 毫米，植物着地点插值取自变形后的三角面。积水表面按水深着色。
- `tundra.py` 和 `garden.py` 在路边种植折叶草、柳兰、抬起的花盘、带籽的禾草、越橘状贴地灌木和低矮的桦树。穗与茎尖共享摆动相位和幅度。根部埋入土中，桦干的管状面沿弯曲树势连续变细。草被中的矮簇为静态实例，长叶和花茎受风。
- `rim.py` 在平台外侧崖顶加入沿倾斜节理剥落的岩片。面向上方的断台有矮灌木。`footway.py` 设置路面、苔衣、白桦表皮、雨水、步道栏杆和路标。`deck.py` 增加镀锌层、压条、紧固件和交错绞接的护网。
- 完整流程已加入 `rebuild.sh`。若只单独复建步道前景，保留原有地形与河道网格并依次运行 `py312 film/foss/garden.py` 和 `py312 film/foss/verify_verge.py`。后者检查网格索引、非有限数值、草根高度、穗与茎的间距、风动权重和贴地情况。首轮两个独立快照无需重建。

### 步道复查

- 第 24 轮将实拍开头与首版、重建版并排。换天光前后，用 `work/foss/v25clear/0001.png`、`v27uhd/0001.png` 与本地实拍转 SDR 的画面缩至 960 × 540，比较上方 110 行和远处山体中央的小块。天空平均 RGB 分别约为 (197, 198, 199)、(174, 172, 172) 和 (162, 160, 162)，远坡约为 (106, 116, 107)、(78, 81, 64) 和 (72, 72, 58)。画面视角及景物遮挡有所不同，这组量值用于检查亮暗关系。选择较暗的低云和远坡，仍留出阳光穿过云底的亮处。
- 第 25 轮修正过尖的裸岩、反光过亮的水洼以及混凝土上的周期圆环。实景岔路与栏杆高度对照见 `survey25/0035.png` 和 `0039–0046.png`。原尺寸查看 `v25uhd/0001.png` 后，缩小、疏开了中间的柳丛，把近处矮灌木换成有卷边和中脉的卵形叶。第 26 轮右边出现柳兰穿过石面的现象，复核石块位置后压低相邻两块岩石并露出花茎。再将水洼边缘的石粒嵌进水面，减轻雨水表面的横纹。
- 第 27 轮步道快照为 `work/foss/archive/trial27/`。实拍和两代步道并排及局部原像素截图在 `work/foss/compare/v27uhd/`，近景 4K 28 样本第 1、20、76 帧分别约 49、46、40 秒。第 1–29、38–49、99–122 帧连续样张为 `work/foss/walk27/`。执行 `bash film/foss/entry_reel.sh` 重制三个短片、接触表、光流统计和对照图。该组使用的是首版远峡谷，供单独查验草木、路边和栏杆。后续将和崖壁及水面合拍校验。

## 第二轮峡谷与河岸

复看 `work/cuts/cut0.mp4` 及本地原片第 32、41、52 秒后，第二、三镜主要改动如下。第一镜越栏后也使用同一套地形。俯仰、亮度、植被分布与河宽根据几处观察角度迭代，未做逐像素照片配准。

| 轮次 | 位置 | 改动和留档 |
|---|---|---|
| 28、29 | 瀑口和两壁 | 测定浅色剥落带、侧瀑岩槽、纵斜交错的节理和裸石岸。第一轮上游石块、白水流线与瀑布接触面保留。调整圆形灌丛和岸边露石。比较图见 `work/foss/compare/v28/` |
| 29、30 | 第三镜 | 用 `granite/lenses29.jpg` 试不同视场，选择 55 号视角过渡到 51 号。第 415 帧还可看到落潭雾团。第 437 帧达到最宽，随后趋缓收住。试片见 `v30lens/` |
| 31、32 | 湿石、碎石滩和上游岩槽 | 4K 复查 `v31native/0415.png` 发现部分水平缝排列整齐，细瀑上游的转折处有几团亮黄草点。削弱局部平行刻痕，去掉岩槽里的植物，推进河弯右岸的粗砾堆积，调整水边草甸的面积。在 `v32north/` 复查原尺寸裁切 |
| 33、34 | 斜坡和光线 | 将 1553 个受地形变动影响的植物根部重新定位，依照接触面的法向补植。调整背阴面的低云反射和外谷空气透视。用 `compare/v34/` 比对同机位亮部和空间层次 |
| 35、36 | 瀑口坡顶与远山 | 在主瀑前的圆坡加小块沿节理剥裂的岩片、柳丛与矮草。远峡谷沿陡坡打开倾斜岩面，保留林带和天际线。独立快照为 `archive/trial36/` |

### 峡谷细节的复建

1. `positions.py` 用实际机位的投影估计画面锚点，`gneiss.py` 把首轮近距地形的两片陡壁各细分为横向三倍、纵向两倍，在局部法线方向挤出深浅交错的节理。东侧覆盖约 67.7 万个顶点，西侧约 44.2 万个。对离支瀑控制线 7 米以内的 53,238 个原插值顶点执行逐项检查。两侧新网格的原分段外围顶点与主体完全重合，检测脚本为 `geoproof.py`。在 `granite/*-masks.png` 中，浅杏色为剥落带，灰蓝为岩屑扇，绿色为潮湿斑块。
2. `wall.py` 用地形上的矿物和植被属性控制色层、裂纹、湿反射和三向投影的岩石纹理。`ranges.py` 把地形延伸处的裂隙和淡色矿脉按坡度排布，最深的阴面和凸面约在 10 米量级。可见的矿物颜色均据照片和现场视频拟合，未据此鉴定岩种。
3. `banks.py`、`spray.py` 原创 6 种弯枝柳和 4 种折叶草。`fans.py` 在浅滩边增加 10,358 块石头，部分用落点所在的网格三角形插值，部分按河道断面单独放置。`ledges.py` 筛选向上、远离水束的岩缝和石台种植，另在已成林的远岸下坡补中小树。`crest.py` 将矮柳和板状岩块嵌进主瀑前的草坡。
4. `rebuild.sh` 含所有步骤。若未改动首轮基础地形、植被和路面，仅重建上述细节可在项目根目录依次执行下方命令。主瀑入水与薄雾由双瀑脚本管理。

```bash
source tools/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1
for s in banks gneiss fans ledges crest windbreak highland exposure promontory basin geoproof verify_highland; do
  py312 "film/foss/$s.py"
done
```

### 复查切点、坡顶、低云和落水

- 第 36 轮连续复拍第 158–185、340–359、386–445 帧，共 108 帧。按 24 帧每秒重看 `compare/turn-36.mp4`、`compare/cut-36.mp4` 和 `compare/rise-36.mp4`，另留接触表。用 `bash film/foss/rise_reel.sh` 从 `rise36/` 的分段 PNG 重做。原始光流在第 120 帧出现极端值，图中栏杆正从下端移出，单向跟踪误匹配。改为往返追踪，剔除越界和回程误差超过 0.84 像素的点，在 960 × 540 画面上，第 120 帧保留 1,418 个角点，位移的 99 分位数为 10 像素。第 387–445 帧用针孔相机已知转动和变焦作预测，保留 99.2% 的角点，每帧预测误差中位数的平均值约 0.12 像素。见 `compare/walk27-registered.csv`、`compare/rise36-registered.csv`。这些统计用于排查摄影机跳变，不能证明水体形态正确。此轮摄影机与最终一致，水雾和右壁随后又有修改。
- 第 37 轮更换右侧黑色岩带上的湿痕和倾斜亮纹。以 4K、每像素 28 样本、0.245 快门拍摄 8 帧，包含步道、双瀑、瀑顶和谷底远景。该组同时生成前景模型，建场约 15 秒，入口第 1、76 帧拍摄约 51、50 秒，跨栏第 121 帧约 73 秒，第 175、252 帧约 74、85 秒，第 388、415 帧约 81、84 秒，第 528 帧约 60 秒。单卡实测显存峰值约 4.9 GiB，进程常驻约 7.8 GiB。见 `v37native/`、`logv37native` 和 `perfv37native`。
- 第 38 轮打散、压低并斜转了瀑口前方两块近似条板的石头，按实拍在支瀑上方补两组深色针叶树。`windbreak.py` 生成四种下垂枝冠，沿弯曲主干分层排列侧枝，再长出向下的细枝和针叶束。共 17 个生长点。水雾第 34 轮和此地形合拍的局部在 `v40native/`。落水点雾舌的明暗变化以及支瀑两级跳水变化可并排查看第 342、388 和 415 帧。
- 低云与远处空气透视使用 `front.py`。第 38 至 41 轮先后比较平缓低云层、更深的紫灰云带、上方透亮的低垂云团和加深的云底。采用第 41 轮。几何和照明按统一机位保留，只有相机看见的世界背景和远处高原表面空气透视作了调整。陡壁、草坡和步道的近景照明不变。`work/foss/compare/cloud/` 的并排图左上是实拍参考，下方为两个试验。第 528 帧远云底在 724 像素宽缩图的横向 147–211、纵向 116–137 区域，RGB 平均值由第 40 轮的 (194, 193, 198) 变为第 41 轮的 (181, 181, 189)。入口及平台的近景 RGB 平均值四舍五入到整数后保持相同。用 `py312 film/foss/sky_proof.py v40 v41` 重做这批检查。第 41 轮单独比较天空使用了早期水体，统一版采用第 41 轮天空和最终水体。
- 1920 × 1080 的 HLG 原始参考经同一色调映射用于比较。转成 SDR 后，实拍第 32 秒右侧浅色面和第 437 帧大致相应区域的平均 RGB 分别约为 (149, 124, 114) 和第 36 轮 (152, 126, 111)，首轮为 (70, 63, 55)。各次镜头朝向和覆盖内容略有差异。测量仅作为曝光检查。可用 `py312 film/foss/gorge_proof.py v36 v38 v40native v42native` 重做并排图。第 42 轮为组装版，沿用第 41 轮的云底、植被及岩壁。

### 复拍前的离线检查

`master04` 中的驱动和贴图完整放在同一快照里。保留 `film/foss/NOTICE.txt`。在项目根目录使用下方命令核对依赖并检查顺播及逆序跳帧。检查脚本不调用渲染器。若只需要快速检查非连续帧，去掉末尾的 `-- --all-frames`。单独检查第 175 帧以后的简化场景时，改为 `-- --lite`。

```bash
source tools/env.sh
SNAP=work/foss/archive/master06
(cd "$SNAP" && sha256sum --quiet -c manifest.sha256)
CUDA_VISIBLE_DEVICES="" blender -b --factory-startup --disable-autoexec --python-exit-code 5 -t 3 -P "$SNAP/film/foss/verify_release.py" -- --all-frames
```

第二轮的地形、植物和河道在 `work/foss` 顶层离线重建，121 个 NPZ 文件逐一比对通过，记录见 `granite/before41.sha256` 和 `granite/rebuild41`。对整片速度和外观的复核仍应以独立成片审查为准。四周远山只按测高数据和照片考证，地质、天色、路面与树种为艺术复原。抬头时的峡谷形状、左侧观景平台、护栏形式、高原道路、支瀑宽度、草甸与雾气的分布和实拍有差别。现场视频中的人物和镜头水滴未重建。

### 统一版核对记录

- `work/foss/granite/all42` 是第 42 轮顺播记录。Blender 按成片参数建场，共 170 个网格数据块，约 1,197 万个基础顶点。每帧读回 68 个水体网格及可见的 14 个近景植物网格，检查非有限坐标，同时检查镜头矩阵、焦距及 13 个环境着色器时间输入。528 帧通过。之后以 19 个非连续帧检查时序，重复帧的网格坐标逐项散列一致。后两镜不检查停在视野外的首镜植物动势。
- 用 `py312 film/foss/print_compare.py` 生成 `work/foss/compare/screening/` 中的两张并排表及八张原尺寸局部。左栏为用户原片的 SDR 对照画面，中栏为首轮 4K，右栏标明当前试拍来源。第 175、342、388、415 帧使用水体第 34 轮与大气第 40 轮的近景试拍，另外四帧为第 42 轮的合成试拍。第 40 轮与第 42 轮的主要差异位于远山和低云。若需要使用全量渲染的准确帧替换右栏，可另行执行 `py312 film/foss/print_compare.py --frames work/master/west2 --name west2`。仅供项目内查看，勿公开本地原片、参考照片及对照表。

## 再核对峡谷尺度

低处河弯、两侧崖头与高处林线另作一轮。此前的统一快照 `master03` 保持独立，可直接比较。第 43–50 轮的主要差别如下。

| 轮次 | 对照以后做的改动 |
|---|---|
| 43–44 | 原片第 52 秒上坡以低灌和裸露的草甸为主。`highland.py` 从六批树丛中按海拔、起伏和背风处保留稀疏的高树，其余降低为柳灌或开阔地。在浅槽内增加 13,621 处矮灌，保留两丛独立定位的冷杉。左侧远山局部减淡低云遮挡 |
| 45–47 | 以实拍第 32、41、52 秒为参照，复核两侧凸岩在画面中的位置。`promontory.py` 分层放样西侧观景台下的浅色崖头和东侧支瀑边的岩柱，再按节理和剥落角度切分。两者共 279,000 个顶点和 557,992 个三角形。首版的水平裂纹过于平行，后来重做了两组交叉斜缝，让表面岩性和相接的大岩壁一致 |
| 46–50 | `basin.py` 调整落潭下游的断面。河槽和石滩按 20 个测站顺着弯道一起改宽窄，上方陡壁随高度递减位移。距瀑布近的区域和上部平台保持原位。调整后的右岸低坡最远横移约 19 米，形状来自实拍推断，不能当作实测地形。水面的天光条带随河心弯折，岸石、灌木和草甸随地势改变 |
| 48–50 | `exposure.py` 用岩面走向与倾斜高度定位浅色露头、近白岩脉及深色凹槽。按两组斜交层面局部外推和内凹，保留支瀑控制线 7.6 米内的 57,547 个原顶点，重新定位 67 处草木。上缘同向的深线沿不同岩层错开。第 50 轮收细浅色竖缘，降低草滩亮度，保留近水面的湿暗反差 |

所有新增几何与遮罩均在工程内生成。此轮沿用前述测高与材质许可，影像不参与渲染。谷底断面、近处台阶和剥落面的尺寸有主观判断，和实地视角仍有偏差。局部高差很大的岩层会留有沿坡拉长的纹理，瀑布顶部灌木的聚散仍比实景规则。

复现整轮可用上文的 `bash film/foss/rebuild.sh`。只重建此轮时可在保留上一轮工作缓存的前提下执行下方命令。树丛位置、两处岩柱、断面变化、瀑布接触点和地形接缝可用最后一条命令验证。

```bash
source tools/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1
for stage in highland exposure promontory basin geoproof; do
  py312 "film/foss/$stage.py"
done
py312 film/foss/verify_highland.py
```

`work/foss/compare/highland/` 中有实拍、此前 4K 试片和第 46、49、50 轮的同方向对照。每列注明来源或帧号。实拍仅为本机参照，焦距与构图相近。第 50 轮对照由 `py312 film/foss/compare_highland.py v50native` 生成。用检查机位第 56–61 号可从谷底、下游和高处回看新岩面，沿两个方向检查新崖头和河道衔接。

第 50 轮冻结试样 `trial50` 使用第 34 轮双瀑。Blender 逐帧验证 528 个机位、68 个水体网格、14 组风动植物和 13 个环境着色器时钟，另作 19 次前后跳帧复核。记录为 `work/foss/granite/all50`。拓扑及位置检查见 `work/foss/granite/validate50`。两处崖头的 836,988 条边均各有两个相邻面，检查 86,997 处植物放置点。两处断面外围 1,428 及 1,100 个原始顶点同主体重合。

4K 复核在空闲的 RTX 2080 Ti 上以每像素 28 次采样进行，使用 GPU 降噪。第 415、528、349、388 帧分别耗时约 93、65、94、99 秒。初次组装约 15 秒。该批峰值显存约 4,889 MiB，进程驻留内存约 7,085 MiB，均为两秒抽样。参数与时间记录见 `work/foss/logv50native` 和 `work/foss/perfv50native`。同机多任务会影响耗时。

独立渲染复拍采用 `work/foss/archive/master04`。与 `trial50` 相比，画面变化只有东侧岩壁采用连续顶点法线，避免将地形采样点间的长三角面当作独立硬边。4K 28 次采样局部对照为 `compare/highland/facets0415.jpg` 与 `facets0528.jpg`，右侧为所选版本。两处仍可见个别狭长斜纹。复查完整 133 个 NPZ 数据的重建散列一致，见 `granite/before50.sha256` 和 `granite/rebuild50`。此次快照包含主场景与第 34 轮水体。若之后选用新的水体试样，仍沿用相同的相机、地形及单位制。

## 步道草坡随风复查

高原开场另做了第 52 轮 CPU 复查。逐帧检查 63,280 枚有独立风动的草叶、1,662 株带穗主茎和 340 株花茎。低矮地被、林中远树与绝大多数灌丛作为背景保持静止，六种近处桦树及其余五种近灌保留原来的微幅枝梢摆动。以下数字只适用于有独立茎秆骨架的三类近景。

- `master04` 中草根与花根始终固定。原来同一草秆各段按权重直接偏移，草叶中心线弧长的绝对相对误差第 95 百分位为 5.62%，带穗主茎为 2.89%，花秆为 1.21%。穗脚对主茎末端的间距全段小于 0.016 毫米。
- 修订后的 `wind.py` 从实际步道网格读取 0.7 米与 1.42 米跨度的坡度，投影沿坡与横坡两组作用方向。在 3.1、5.7、2.74、7.48 弧度每秒的四个频带上，按茎长和局部位置求有阻尼振子的稳态相位和增益。风场与阻尼参数是视觉近似。主风相位沿场景中的 X、Y 两轴缓慢推进，短叶响应更快。用绝对场景时间求值，每段切向量在受力后归一到原长度，再从固定根部逐段累加。横截面、穗梗、穗轴侧枝、颖粒、附着叶片及花瓣跟随各自的连接点转动。没有逐帧累积的历史状态。
- 修订后第 1–174 帧草根与花根的最大位移均为零。三组中心线弧长绝对相对误差第 95 百分位分别为 0.00520%、0.00227% 和 0.00123% 以内。穗脚、穗轴侧枝、颖粒、花叶与花瓣连接点的最大间隙分别约为 0.026、0.022、0.031、0.027、0.026 毫米，包含场景坐标以单精度存储产生的误差。草叶末端速度的第 95 百分位约 0.074 米每秒。按机位焦距和景深距离换算，视锥内草叶的弧长误差第 95 百分位约为 0.0013 个 4K 像素。这个换算没有剔除被挡住的茎叶，也没有将叶片方向投影到画面，不能当作画面中实际的像素运动距离。
- CPU 可在项目根目录执行 `source tools/env.sh` 和 `py312 film/foss/verify_wind.py`。脚本逐棵核对首镜全段，并以逆序抽帧验证 174、76、131、1、76 帧的顶点数组逐项一致。旧版和修订版的完整量测见 `work/foss/airflow/original.txt`、`candidate.txt` 和 `links.txt`。隔离的 Blender 往返检查为 `work/foss/airflow/blender-trial52.log`。保留的旧版快照仍可独立复建。

## 水体复查

独立快照 `master06` 从 `master04` 派生，采用双瀑第 39 轮。步道高草按第 52 轮的等弧长约束随风弯曲，地形、植物静态形状、相机、天气、材质贴图和河道缓存沿用已复核版本。更新的水体文件为 `film/falls/flow.py`、`film/falls/shaders.py`、`film/falls/verify.py`、`film/falls/README.md`。两版各有独立的文件清单及散列值。
