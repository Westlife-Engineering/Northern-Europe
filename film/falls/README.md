# 双瀑与飞沫

两道瀑布的水束、湍流、雾滴和着色在 Blender 内生成，单位为米。上游地形、河面及镜头见同级 `foss` 目录。指定帧可独立生成，水流不需要先烘焙前序帧。正式画面由 `film/foss/main.py` 集成。在同一进程里只调用一次 `falls.build(MAIN, SIDE)`，每帧在 `scene.frame_set(f)` 后调用 `falls.update(f)`。联渲时用 Cycles 96 次透明反弹。第 348 帧的部分飞沫在较低上限下会出现不连续的暗边。

在工作树根目录运行。先准备好地形和河道缓存，再选空闲显卡替代示例中的 2。

```bash
source tools/env.sh
nvidia-smi
CUDA_VISIBLE_DEVICES=2 tools/render.sh -t 4 -P film/foss/main.py -- --frames 175 260 348 390 --width 1280 --samples 6 --lod 2 --out work/falls/check
CUDA_VISIBLE_DEVICES=2 SHOTS='close full pool reverse' SPP=6 W=1280 VER=test tools/render.sh -t 4 -P film/falls/test.py
```

第二条渲染命令仅用于水体单测，以简单置景和固定光照观察水柱。它可用 `BEGIN`、`END`、`STEP` 设置帧范围，不含末帧。地形联渲请用第一条。地形、上游河床和机位确定后，瀑口与落潭位置从 `film/foss/placement.py` 读取，上游水面取自 `work/foss/inlet.npz`。绕石流线和副瀑浅滩使用 `work/foss/blocks.npz`，由地形组建立的 `blocks` 对象提供湿岩材质。修改河槽或岩石后应重建对应缓存。单测没有该对象，会略去副瀑浅滩的碎石。

## 观察与实现

- 主瀑从黑岩间冲出，中段两侧有亮度较低的散流。沿主水束计时，重力为 9.81 m/s²，以经验阻滞项近似空气掺入，当前落差约 138 米，到潭面约 5.7 秒，入水速度约 42 米每秒。每条水束的横截面、湍动相位、泡沫和破碎图案随流龄推进。
- 副瀑先沿高岩斜槽分流，在浅滩急转，再次越过坎口。控制点由正反视角与地形共同定位。先对各坐标作限制斜率的插值，再沿弧长平滑约一米的范围。根据各段高差更新动能，按行程和经验损耗系数模拟空气掺入和岩坎碰撞。
- 潭面白浪和溅射分开计算。飞沫按抛物线回落，池面泡沫由向外减速的径向坐标驱动。高处慢雾随谷风上扬。水雾用带噪声的透明散射近似，按局部坐标内视线穿越椭球的弦长衰减。明暗和散射含艺术调节。未做全峡谷求解或实测流量反演。

## 对照来源和许可

地形组使用 [Kartverket 的挪威 DTM](https://www.kartverket.no/api-og-data/terrengdata)，经 [Mapterhorn](https://mapterhorn.com/) 提供，2025 年获取的 1 米数据，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。峡谷和河岸经过重采样及手工调整，水束和落潭位置据此拟合。地形来源记录见 `refs/valley/attr` 的 `no` 条目。副瀑岩块复用项目生成的几何与地形组湿岩材质，其中含 [Poly Haven](https://polyhaven.com/license) 的 CC0 贴图，清单见 `film/foss/materials.sh`。

以下实景仅在本地比对，水体画面中不使用实拍像素。第三方影像权利归原权利人。暂存网页、截图与帧表不随工程发布。

- 用户私人视频 `private/voringsfossen.mp4`，按 1 秒步长通看双瀑段，20–45 秒以每秒 6 帧复核连续运动，39 秒核对崖壁遮蔽、滩折和雾柱偏移。仅本地解码。
- [Wikimedia Commons 双瀑](https://commons.wikimedia.org/wiki/Category:V%C3%B8ringsfossen_and_Tysvikjofossen)，`refs/img/double-00,02,07` 分别用于正反视角和台地水道，`commons-05,07` 用于主瀑的分股和潭面。原始图链接在 `refs/candidates.json`，各文件按 Commons 单页许可，未再分发。
- [The Photo Hikes](https://thephotohikes.com/voringsfossen-waterfall-hike/) 与 [Mads Eriksson](https://www.madseriksson.no/archives/3905)，`refs/falls/hikeurls.txt`、`floorurls.txt` 对应桥侧和谷底照片。只作形态比对。
- [Pål Sundsøy，AirVūz](https://www.airvuz.com/video/V%C3%B8ringsfossen---Spectacular-waterfall-in-Norway-4K?id=596d2560384b8e2880e62eba)，匿名浏览器播放约 125 秒全片。约 11 秒近似正射，22 秒副瀑转折，74 秒谷底反拍与主瀑分股。以浏览器播放时序核对截图，`work/falls/air-05.png`、`air-10.png`、`air-35.png`。
- [Fjord Norway 短片](https://www.mynewsdesk.com/fjord-norway/videos/11-voeringsfossen-dot-mp4-119547)，由地形组取得。查看前 33 秒帧表，重点是 0–10 秒分股、15–21 秒上游灰岩和白浪、22–29 秒观景台及瀑身比例。

## 关键返工

- 初版以水束和水雾分层建立出水质量，边缘偏齐，雾的外轮廓近似形体边界。第二轮加入随流散出的水珠，按局部弦长近似散射厚度，弱化椭球硬边。
- 第三轮收窄副瀑并分支。联渲时发现潭面出现暗弧。在相同镜头将透明反弹次数由 18 提高到 48，问题仍在。第四轮取消雾层背面重复采样，检查第 348 帧，暗弧消失。
- 第四轮以第 248–277 帧连续试片核对水流相对镜头的运动。检查地形高度后发现副瀑转弯处三次插值过冲约 1.6 米，改为限制斜率的单调插值。第五轮按河道缓存补上游白水过渡。
- 第六至七轮沿水柱布置 864 个独立运动的三维雾团，分别按空气阻滞推进。质点速度决定顺流拖影长度，水面高频纹理用两点求积近似 1/48 秒曝光。4K 局部试片暴露出飞沫边缘的菱角，改为按各粒子中心距离软化。
- 第八轮的扇面喷射在第 348 帧形成突兀尖峰，弃用。第九轮让 192 群水花沿不同方位、仰角和空气阻滞系数抛出。第十至十一轮重新核对原片 49–52 秒与地形高程，将副瀑起点向上延伸约 35 米，校正岩缝中的细水宽度。此段属目测拟合，未取得现场各岩坎的独立测量。
- 第十二轮从 `work/foss/blocks.npz` 获取岩块尺寸，近似求绕流速度势和流函数，用于变形流线、迎水隆起和侧方尾流。上游水面与石块接触处加入局部遮蔽和抛射飞沫。第十三轮按地形组复核反馈，在潭面外缘补一层随距离减速的泡沫和近水漂雾。副瀑终点侧向扰动收敛到给定潭心。
- 第十四轮按 HLG 原片复核，缩细副瀑岩缝中的水束，修正潭边回流网格的折叠，把落潭雾分为亮核、低空横向喷雾和沿谷扩散的细雾。第十五轮贴合岩阶，补碎石分流。4K 检查在主瀑入潭处看到新的局部灰边。第 348 帧射线检查发现个别视线穿过五十多层薄雾和水滴，原 24 次透明反弹过早截断。64 次与 96 次测试片耗时接近，联渲取 96 次。
- 第十六至十七轮纠正反向机位水面与浅石的交错锯齿。增加独立移动的细泡，降低绕流纹理过度拉长的程度。按岩阶损耗重新计时，缩暗副瀑高处，扩宽落上浅滩前的水扇。
- 第十八至十九轮对照实拍 33、41、45、47、52 秒附近的岩缝和水色，收敛远岸暗水区与瀑口的白浪边界。第 348 帧副瀑落点有放射状亮纹，逐层关闭泡沫、飞溅和水束后查明，极坐标波高在中心点附近随方位跳变。将波高、角向扰动和纹理半径在中心附近平滑收敛，复验脚本再检查中心环高度。
- 第二十至二十一轮按岩块真实三角网格查询水边最近点，用岩面朝向区分迎水面和背水面。检查第 175 帧发现水珠像一串白点，缩小水珠，混入较宽的低密度飞沫，再用水脉的相位调节起伏。地形组缩小、磨圆和下沉部分石块后重新查询距离。
- 第二十二至二十三轮对照原片 49–52 秒，在副瀑岩缝中交替收窄和展开水线、减淡受遮挡处的水雾。保留露出崖面的斜跌。第二十四至二十五轮修正第 175 帧上方近圆的深水区，沿流线分出两道绕石尾流。

## 复验

在本树内运行以下命令，无需渲染图片。它检查主瀑下落时间和速度、两处落潭定位、网格有限性，以及跳帧后再次生成相同对象顶点和着色参数的结果。制作时用第 1、175、260、348、390、528、354 帧检查，再以不同顺序回到其中五帧。当前 `MAIN` 参数的主水束从唇口到水面用时 5.675 秒，入潭约 42.08 米每秒。副瀑水线最高约 28.00 米每秒，岩阶区平均约 8.83 米每秒。这些速度来自模拟。短测记录见 `work/falls/verify.log`。在下列命令后添加 `-- --all-frames`，即可检查 1–528 帧，并回到第 175、1、348、260、528 帧比较顶点与着色属性。第十九轮全段检查通过，见 `work/falls/verify-all19.log`。第二十五轮含湿岩和新增飞沫，共 56 个对象和 1,204,950 个顶点，复验日志为 `work/falls/verify-all25.log`。顶点数随岩块缓存变化。

```bash
source tools/env.sh
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 blender -b --factory-startup --disable-autoexec --python-exit-code 5 -t 1 -P film/falls/verify.py
```

局部连续试片 `work/falls/motion12.mp4` 为第十二轮 960 像素宽、24 fps 的四组测试片段，按第 175–186、259–282、339–350、384–395 帧拼接，组间直接跳切。四组只供检查水流相对岩面的运动。第 348 至 349 帧也是实际镜头切点。早期池边过渡复查见 `work/falls/v13`。其他代表帧为 `work/falls/v12/0175.png` 的绕石流线、`work/falls/detail12/0260.png` 和 `0295.png` 的 4K 局部，以及 `work/falls/v11/0528.png` 的副瀑源头。这些测试使用同期的地形、植被和照明版本。

### 4K 局部与连续运动

下列命令从正式场景截取 3840 × 2160 原始像素区域，12 样本，镜头快门占帧长 0.245。水束自身使用前述独立曝光近似。这组试片只检查 175 帧及以后的水体。若改测 1–174 帧，应给渲染命令加 `--all-scene` 以装载近景植物。已有帧自动跳过，改动场景后请改用新输出目录。以下目录按第二十五轮复验命名，地形、照明和正式机位后续仍可能调整。

```bash
source tools/env.sh
nvidia-smi
CUDA_VISIBLE_DEVICES=2 tools/render.sh -t 4 -P film/falls/proof.py -- \
  --batch lip 175 182 --batch chute 260 260 --batch pool 348 348 \
  --batch pair 390 390 --batch shelf 385 390 --batch feeder 455 458 --batch feeder 528 528 \
  --shutter .245 --samples 12 --out work/falls/native25
CUDA_VISIBLE_DEVICES=2 tools/render.sh -t 4 -P film/falls/proof.py -- \
  --batch full 390 390 --batch full 457 457 --batch full 528 528 --width 1920 \
  --shutter .245 --samples 12 --out work/falls/full25
CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 blender -b \
  --factory-startup --disable-autoexec --python-exit-code 5 -t 1 \
  -P film/falls/projection.py -- work/falls/native25
OPENBLAS_NUM_THREADS=1 py312 film/falls/continuity.py work/falls/native25
```

`work/falls/native25/qa` 包含逐帧图、24 fps 的局部短片和相邻帧测量表。对于编码器需要偶数宽高的场合，片段裁掉右侧或下侧至多一列或一行像素，原始 PNG 保持不变。程序在暗岩上配准前后帧，估计相机旋转，使用半分辨率的 DIS 光流检查亮部纹理。表中 `dx` 和 `dy` 是折算回原分辨率的像素位移中位数，向右和向下为正。测量同时包含白水、飞沫、雾、亮岩和局部天空。低纹理区域、遮挡及过小的副瀑会降低测量可信度，结果仅用来辅助判断连续性。水体轨迹速度另由 `verify.py` 给出。

`projection.py` 按同一帧机位和镜头焦距，把中心水束上相差 1/24 秒的点投到像平面，得到去除相机运动的预计位移。`continuity.py` 写出的 `*.motion.csv` 对照这一位移与渲染结果在同一位置测得的光流。相机改版后优先读取每帧对应的 `.view.json` 参数。下表取第十九轮连续试片 `work/falls/native19/qa` 每组 11 对相邻帧的中位数，单位为原始 4K 像素每帧。像素坐标以右、下为正。模长比先对单帧对计算后取中位数。

| 观察窗口 | 中心轨迹预测 (x, y) | 画面光流 (x, y) | 画面与模型的位移模长比 |
| --- | --- | --- | --- |
| 瀑口 175–186 | (10.30, 2.02) | (10.20, 2.05) | 0.991 |
| 中段 260–271 | (8.94, 18.36) | (8.78, 17.51) | 0.959 |

副瀑高处只有数像素宽，常规光流会跟踪到背景岩壁。因此另存 `*.strip.csv`，沿水束中心与两侧各六个像素范围，在配准后扣除时间均值，再比较相邻帧的纹理错位。时间间隔每格 0.01 秒，24 fps 正常流水的相邻帧约相差 4.17 格。

第二十五轮按更新后的机位和岩块渲染 22 张 4K 局部试片。瀑口 175–182 帧的 7 对相邻帧，中心轨迹预测位移为 (10.286, 1.975) 像素，画面光流为 (10.205, 2.003) 像素，按前表方法得到的模长比为 0.994。沿水线比较时，瀑口 175–182 帧、副瀑岩阶 385–390 帧、上部细流 455–458 帧分别在间隔 4 格时获得最高相关系数 0.846、0.875 和 0.768。上部细流只有 3 对相邻帧，代表这段短片中的局部运动。

这项比较只验证可见纹理是否跟随水束。落潭中心被慢速水雾遮住，不能用该区域的光流反推水束入潭速度。光流算法也无法区分每一颗水珠。私人原片只能帮助判断外观和相对运动。

### 私人实拍对照

```bash
source tools/env.sh
bash film/falls/reference.sh
py312 film/falls/compare.py work/falls/native25 --full work/falls/full25 \
  --before work/falls/proof13 --history --out work/falls/compare/boards
```

对照板保存在 `work/falls/compare/boards`，只供私人审片。左页原片由 FFmpeg 在本机从 HLG 映射到 SDR，使用 Mobius 曲线，每秒抽一帧，标注时间取近似秒。右页是三维渲染。拍摄位置、视角、水量与曝光未做逐像素配准，标出的裁切位置用于比较明暗和结构。未提供私人原片时可略过这一节。带 `-change` 的图用于比较两次渲染，带 `fix-` 的图标出关键返工。历史图依赖保存在 `work/falls` 的早期测试，没有原文件会自动略过。

第 390 帧的 `wide.jpg` 和 `pair.jpg` 可查看全景与双瀑局部。对照原片可见主瀑上游露出岩块的数量、落潭泡沫范围有差别。副瀑高处在实拍中受暗岩遮掩更多，试片的水线较连续，参见 `feeder.jpg`。这些细节受机位、浅滩地形与水量拟合影响。

## 初剪后复核和第 34 版

初剪独审见 `notes/cut0-west.md`。第二轮所有审片资料在 `work/falls/second` 内。旧水体源文件保留为 `old25`，V34 的渲染源为 `v34/src`。V26–30 使用地形快照 trial31，V30b 起使用 trial36，以便在地形组继续调整时保持同一轮对照的光照和岩面不变。最终地形及布光由地形组统一。本轮没有引入外部水体素材或新的贴图。

- V26–28 查明左侧直白边来自白沫与陡岸相交。降低背水侧的回流白沫和雾底亮度，增加低位横向雾舌，飞沫向河道和对岸分别散去。V27 的沿谷雾团显得像第三根水柱，降低浓度并缩短近侧雾团的行程。
- V29–30 依据第 505 帧的相机视线与岩缝交点校正高处细流，使上段先隐入裂缝，再分成强弱两股。按 `work/foss/fault.npz` 的实际岩面放置坎石，局部接触点决定石块朝向。第 31 版让石后水隙显出青灰色和顺流的细泡，减小瀑口飘散的亮点。
- V32–33 将两层岩台之间的自由水束改为受重力弯曲的轨迹，按实际流路长度与阻力更新纹理和雾团的时间。V34 试片中这段落差 51.88 米、水平跨度 24.38 米，流路中心线与二次曲线拟合的均方根误差约 9 厘米。各处位置取自模型，只用于检查形态。岩台 154 块石中 152 块直接与岩壁相交，另两块和已有石块相接，复测见 `native34/shore.log`。
- 第 342 帧逐组隐藏水雾、雾团、飞沫、泡沫和主水束，比对 `components/sheet.jpg`，左上为完整 V33，其余图注为隐藏的组。V34 在入潭前收窄随水柱而下的低密度雾团，横向喷雾从近水处展开，保留小块亮心。第 342 帧以左上角为原点，横向 [1813, 2217)、纵向 [963, 1237) 的灰度不低于 187 的像素约占 77%，原先试片为 98%。测量针对未经全片调色的 4K 局部 PNG，样本和地形变化会影响绝对值。

### 复查方法

`native34` 采用 3840 × 2160 像素的相机视场裁切，11 个采样，0.245 帧相机快门，切点禁用相机运动模糊。五组共 80 张。与正片相同，帧号从 1 起算。示例的 8 号卡须按现场空闲情况替换。运行时应使用新的输出目录，渲染脚本会跳过已有帧。

```bash
source tools/env.sh
nvidia-smi
D=work/falls/retest34
FOSS_GPU_DENOISE=1 CUDA_VISIBLE_DEVICES=8 tools/render.sh -t 4 -P film/falls/proof.py -- \
  --shutter .245 --width 3840 --lod 1 --samples 11 --out "$D" \
  --batch lip 175 190 --batch feeder 513 528 --batch shelf 384 399 \
  --batch pool 325 348 --batch pair 349 356
CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 blender -b \
  --factory-startup --disable-autoexec --python-exit-code 5 -t 1 \
  -P film/falls/verify.py -- --all-frames
CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 blender -b \
  --factory-startup --disable-autoexec --python-exit-code 5 -t 1 \
  -P film/falls/projection.py -- "$D"
OPENBLAS_NUM_THREADS=1 py312 film/falls/continuity.py "$D"
```

复查脚本 `work/falls/second/shore.py` 在 Blender 内读取该目录的 trial36 快照。它仅检测初剪后这版水体和试片地形。若改动岩位或重新生成地形缓存，应针对新版本重新执行检测。全段几何复验见 `native34/verify.log`，528 帧逐一检查了坐标和属性的有限性，跳帧重算五个代表帧时，几何和着色属性校验值均一致。

### 动势核验

`native34/qa` 保存逐帧表、每秒 24 帧的局部短片和测量值。第 175–190 帧去除机位旋转后，瀑口水束的投影位移中位数为每帧向右 10.29、向下 1.97 像素，沿中心线附近测得的光流中位数为向右 10.21、向下 2.01 像素。水面反射、泡沫聚散及遮挡会改变测得的局部位移。

第 513–528 帧的细流只有几像素宽，稠密光流易受不动的岩壁支配。按模型中心线每 10 毫秒采一个点，扣除各点长时均值，再比较相邻帧水纹。在 24 帧每秒的条件下，预期每帧移动约 4.17 个采样间隔。对 15 对相邻帧，最相关的位置均为顺流 4 个采样间隔，相关系数中位数 0.919，原地比对为 0.519。示意图见 `native34/qa/feeder_streak.jpg`。上半部对齐岩面后分帧排列，下半部横轴沿流路向下游，纵轴为帧号，斜纹表示亮暗起伏沿水流传播。这项检查用于验证相对于模型轨迹的运动连续性，不能由此推断现场实测流速。

第 325–348 帧以第 342 帧岩岸为准配准。落水中心取样框的亮像素占比在 72.8% 到 77.2% 之间，中位数 75.7%。第 342 帧近岸交界横向灰度梯度的第 99 百分位数从旧试片的 12.1 降到 5.0。逐帧图 `native34/qa/registered_bank.jpg` 可逐帧复核雾幕后露出的岩角。此处宽束的固定中心线信号受滞留水雾影响，沿线相关峰值对应零位移。采用宽束光流交叉检查，落潭前白水投影位移中位数为每帧向右 7.31、向下 16.17 像素，测得光流为向右 7.26、向下 15.34 像素。

原片与试片见 `boards`，仅供私人比对。原片为 HLG 转 SDR 后的近似区域，无法逐像素裁准。相较实拍，试片的主瀑上游露出更多小石块，副瀑入岩裂缝深浅和岩台植被形态仍有差异。可用上一节的 `compare.py`，渲染目录改为 `work/falls/second/native34`，前版目录改为 `work/falls/native25`。整套工程仍以三维重建画面为准。

## 末轮水体修订 V38

以 `work/foss/archive/master04` 的岸线、灯光与主机位为基准。本轮镜头参考为本地原片 HLG 到 SDR 的第 32、52 秒近似视域。对照图 `work/falls/tail/{both,gap,fog,slot}-v38.jpg` 只供本地审片，原片像素未参与渲染。各版独立脚本保存在 `work/falls/tail/v35` 至 `v38` 的 `src` 目录，前一版本见同级 `base34`。

- 第 175、415 帧主瀑远岸白沫挤满暗水。按岸距和回流区形状增加网格属性 `pocket`，让部分含气量较低的水露出来。保留穿过暗区的白水细舌，缩窄了 V35 过深的暗区。
- 第 415 帧落潭后的雾在原片沿谷地上扬。用两条宽度、相位、消散距离各异的三维网格随风形变，沿程纹理按 7.64、6.85 米每秒平移，淡化早先的低雾。V36 至 V38 降低连续亮束的密度。以相机入射方向与网格法线的点积软化轮廓。两股雾会被岩壁遮挡，换机位依然留在同一三维位置。
- 右瀑高处暗槽露出的岩面过亮。缩小伸入瀑面的几块石头，按高度分配湿岩材质，增加撞上石台处的细流分叉和展宽。第 528 帧沿槽流下的细线穿过石台前缘，仍有部分被石头遮住。
- 第 415 帧左岸有一颗醒目的圆形亮点。反投影定位到冲向岸壁的第 37 号雾团。喷雾外形以连续的三维起伏扰动，靠近背光岩面的整组颗粒按位置渐淡。对照见 `dot-check.jpg`，连续帧见 `native38/qa/edge.jpg`。检查点只用于测量，改动随三维模型生效。

### 复验方法

以下命令从工程根目录启动。先以 `nvidia-smi` 核实空闲卡，再把 `GPU` 设为实际分配的设备号。复验使用 `work/falls/tail/scene` 的独立快照，输出到新目录，已有帧会被跳过。

```bash
source tools/env.sh
D=work/falls/tail
CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
  blender -b --factory-startup --disable-autoexec --python-exit-code 5 -t 1 \
  -P film/falls/verify.py -- --all-frames
CUDA_VISIBLE_DEVICES="${GPU:?}" FOSS_GPU_DENOISE=1 tools/render.sh -t 4 \
  -P "$D/scene/film/falls/proof.py" -- --shutter .245 --width 3840 --samples 12 \
  --out "$D/retest" --batch mainfog 409 420 --batch gap 409 420 \
  --batch upper 519 528 --batch source 175 184 --batch mist 342 348
bash "$D/qa.sh" retest
py312 -B "$D/fleck.py" retest
py312 -B "$D/plume.py" retest
py312 -B "$D/strip.py" retest upper
py312 -B "$D/stats.py" retest
```

### 检测范围

`work/falls/tail/v38/verify.log` 记录 528 帧和 5 个跳帧复算的检查结果。70 个物件共 1,404,858 个顶点，几何和网格属性均为有限值，复算校验值一致。主瀑从唇口至落潭 5.675 秒，入水约 42.08 米每秒。副瀑峰值约 27.98 米每秒。154 块增补岩石中 152 块直接贴合岩床，另两块经邻石相连。水体运动、流速和气雾是按可见形态拟合的三维近似，未进行全流域流体或空气动力学求解。

`native38/qa` 保存 4K 像素密度下的五组局部连续帧检查表与 24 帧每秒的短片。第 409–420 帧按相机内参和转角对齐后，两股雾的不同取样位置先以 3.25 像素标准差的高斯滤波抑制采样噪声，再检查相邻帧。两个区域平均灰度的单步变化都小于 0.16 灰阶，首尾逐像素平均绝对差分别为 6.97 与 6.10 灰阶。细节变化可在 `native38/qa/plume.jpg` 中观察，数据见 `native38/plume.csv`。

第 519–528 帧右支岩缝内窄流的九对相邻帧，相关性峰值均出现在顺流 4 个采样间隔，约等于一帧用时。峰值相关系数中位数 0.942，原地比对为 0.344，见 `native38/qa/upper_streak.jpg`。第 175–184 帧主瀑口投影位移中位数为每帧向右 10.33、向下 2.21 像素，光流实测为向右 10.28、向下 2.19 像素。第 342–348 帧主瀑落水前同类位移由模型预测为向右 7.42、向下 16.20 像素，测得向右 7.14、向下 15.54 像素。

## 定稿 V39

在第 175 帧原始 4K 像素下，两块大石下游出现形状突兀的深色小孔。把摄影视线与水层、主岩体及石块逐一求交，发现局部岩槛高出水层。V39 在这处约 6 米长、3 米宽的河槽内让水面随岩槛平滑抬高，中心约 0.7 米，边缘自然减至零。石块迎水面的浪花发射位置随新的水线更新。岩槛下游一窄条暗岩仍会在浪头经过时短暂露出。其余水面保留 V38 的做法，主瀑落水轨迹、副瀑及雾层未改。

从工程根目录以 `work/falls/tail/scene39` 替换上一节的 `work/falls/tail/scene` 可复验此版。使用 `--batch source 175 184 --batch gap 415 415 --batch source 197 197` 复现这一轮针对改动区的局部试片。比较图位于 `work/falls/tail/v39/stone.jpg` 和 `boulders.jpg`，左侧是 V38，右侧是 V39。连续段保留在 `v39/qa`，几何校验记录见 `v39/verify.log`。
