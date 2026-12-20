# 《挪威印象》制作笔记

2026-12-19 22:49（UTC+8）开始。约 50 秒的记忆片段，时间线为 24 fps，第一张是 0001。Blender 5.2.6，单机多卡，Cycles CUDA，米制，36 mm 画幅宽。原片仅在本地解码。图像由场景重新渲染。

| 段 | 帧序 | 画面任务 |
| --- | ---: | --- |
| 峭壁边 | 1–174 | 从贴着草坡的栈道走向护栏，越过扶手向下看 |
| 水的落差 | 175–348 | 跟随主瀑下落，保留喷雾与潭心冲击 |
| 双瀑 | 349–528 | 从两股水看向逐渐远去的峡谷河道 |
| 河石 | 529–660 | 沿着水边的蕨丛移动，近看驻波、溅沫与回流 |
| 草坡 | 661–720 | 贴近雨后花茎，先从草场望见红房子 |
| Lunden | 721–872 | 沿 Flåmsdalsvegen 朝北走，转向屋檐外刚出现的 Brekkefossen |
| 铁路 | 873–996 | 村庄的另一面，列车穿过草坡 |
| 河谷 | 997–1200 | 在河岸停下，留给音乐和中英片名 |

## 对照与修订

- 原片 20–45 秒的河道汇合、右侧褐色剥落岩层及主瀑白水是第一段的定位依据。最初的地形只有大轮廓，后续换入 Kartverket DTM，依据实景补入碎岩、植被、栈桥与护栏。用 0175 与 0390 核对水、岩层与落点。早版的水束太整齐，贴壁瀑拐弯生硬，水雾有轮廓。加入多束、飞沫、随水下落的雾团和快门积分后再检查上游接触。开场后移，给草坡和道路留时间。
- 看过两岸、火车前方和山上的反打。由开放数据生成的地图在 `work/flam/map.png`，北朝上，单位米。与本地的步行地图（朝向相反）、航照和行车实录相互校验。谷底投影为 ETRS89 / UTM 32N，原点 E397300 N6747600，东、北、高。原始矢量图中有建筑群合并或附房混在一起的情况。按单栋朝向、实景照片和地形拆分重建。
- 河流特写是一个独立的局部水槽，并未实测每块卵石的位置或当日来水。河床三角形从实际三维石块导出，在 1536 × 1024 网格上做浅水求解，每帧 52 个时间步，前 8 秒预热。泡沫量由汇聚与涡量估算，另做细波输运、弹道飞沫和贴面的短寿命气泡。第一次试帧背景露出计算范围，补了远水与对岸。第二次横移过半蕨叶遮住主石，反向调整并压低前景。独立看完 `work/cuts/river1.mp4` 全部 132 帧后，在 00:22–00:23 的远水上发现规则的菱形反光，00:25 附近的白沫过实。将多方向波列做局部折射，对主石后方的白沫做输运调制，降低高光并加入沿流速的形变快门，重做 598–621 的连续试片。4K 使用 24 采样上限。
- Lunden 东侧铁路旁反向看西坡，实拍 `refs/flam/houses/p5.jpg` 内幼儿园的位置确认了红房子是哪一栋。先以近似列车视点 `work/flam/scout/0650.png` 核对，另选更低的草地机位。此处 0650 是勘景用编号，正式片中的 0650 仍是河水。
- 16 个河谷选点见 `work/flam/views/`，1005、1006 落在建筑内，排除。平坦地面和同色远山属于未完成的试景状态。

### 低机位与反打，制作约第 50–75 分钟

- Fjord Tours 的[列车视角照片](https://res.cloudinary.com/fjordtours/image/upload/w_auto/dpr_auto/c_fill/f_auto/q_auto/c_limit%2Cw_3840/v1/norway/transportation/scenic-train-rides/the-flam-railway/red-house?_a=BAVMn6B00)和试镜见 work/flam/compare/01.jpg、02.jpg。红屋宽度占画面从 29% 调近 24%，相机回到轨道中线。lunden、curve、finale 三张航照测绘核对图在 work/study，格点是米，带标注。车头实录 [BV1kT411T7QZ](https://www.bilibili.com/video/BV1kT411T7QZ/) 持续观察过小教堂方向行进途中第 118–243s 左右的车道平交、铁路弧线、站台、护坡与花带，截帧索引和播放日志保存在 work/study/rail*.jpg、rail*.log，字母 c 的区段到 039 为止。另查上下游河岸砌石、植被和绿色客车的实拍，见同处 upstream、el18、walk2。
- 谷底道路、牧草地、溪床与山脚 DTM 以 2m 栅格对缝。早期试片中谷口远山竖缝来自林区截断，已延长东部林区并渐隐。南向暗部和山脚空地见 work/flam/compare/03.jpg 与 work/flam/rayS/。云隙光由同一片三维密度场的两次光线积分生成，包含场景照明、可见天空与太阳透射。12 次移位对比存档在 work/flam/weather/suns.jpg。云影随风向东北移动。
- 初版地面及建筑见 work/flam/hamlet。加上逐片搭接的屋瓦、檐沟、门廊、低矮附房、窗框、窗帘和窗内摆件，再加绿篱、灯杆、链网、消防栓、校园木火车和滑梯。4K 局部 work/flam/compare/glass0.jpg 中玻璃有采样斑点，女贞篱的上边有一道暗带。摄像机反打 work/flam/compare/back.jpg 看到路肩悬空。尝试用本场景从窗前向东北渲染的一次辐射贴图替代玻璃高频反射项。结尾在 1198 帧树丛横移遮挡谷口，见 work/flam/groveS，改动遮挡与树叶比例。此段的气象、植栽及院内细节均是根据实景推定。

### 颗粒、前景风动及铁路视点，制作约第 75–99 分钟

- 河水第四版 4K 的 132 帧于北京时间 00:07:34 完成，在 work/master/river 和 work/cuts/river4.mp4。4K 原像素观察第 591 帧水面气泡竟有规则菱形。对照近距离的岩石和激流实拍 work/study/bubbles.jpg，将原八面体代理改为两级细分球，插值表面速度和飞行速度。第五版气泡有白色扁圆感，第六版用连续速度构建形态键做快门积分，增加薄膜透光，降低气泡占据率。对照见 work/river/look/foam6.jpg。第六版重新逐帧渲染。
- 红屋背光窗和绿篱修订在 work/flam/compare/04.jpg，远景林线、断崖及瀑布另外校正中。Flåm 小样按近景草与花、村落、山坡和远林分配精度。逐叶改变曲率及色素，按 0.87 东、0.49 北的水平风向叠加大风团、枝头小风及草浪。参考车旁白花带和山村田园的实拍 work/study/meadow2.jpg，此外 [四月峡湾旅行](https://www.bilibili.com/video/BV17W411L7yt/) 从车窗见到冬季住宅的侧部、阳台和院墙，截帧见 work/study/trip1.jpg。
- 新参考 [铁路南向俯拍](https://cdn.sanity.io/images/ycnqsi1u/production/50b07d181b39a2df0110067cd02c026515b7680c-5509x3409.jpg?auto=format&fit=clip&q=75&w=3840)。针对其 1240 像素宽缩图，用道路口、站区和木屋平面点对应求稳健最小二乘，在地面高程约束下解算到近似局部坐标 (82.8,842,40.47)，角度接近从正南向东约 6.3°，水平焦距换算约 64mm。校验 work/study/tie.jpg，黄色点线是重投影的实际铁路走向，误差主要在个别建筑与远村交会点。试片 work/flam/compare/train-base.jpg 使用调度用色块定位列车，尚未细化。补查反打，逐个排除机位被树冠及建筑遮住的情况。试片后重算远山背坡残雪和林线。

### 反打、车身与河面的返工，约第 105–135 分钟

- 补看第一视角铁路视频 [BV1kT411T7QZ](https://www.bilibili.com/video/BV1kT411T7QZ/) 第 84–149 秒，补齐跨河段、桥下弯道与近站区间的过渡。截帧及播放状态在 work/study/upwalk/d*、work/study/railearly.jpg。后两次尝试打开的 YouTube、Vimeo 页面都没有可播放的片段，未用作考证。补充的实景和检索来源在 refs/flam/{farm,houses2,school,lundenfoot,el18,train}，各目录的 list 从 1 开始对应文件编号。只取经交叉核实的照片，搜索中有别处学校、教堂和不同季节的图片。
- 据[挪威事故调查局报告 2020-06](https://havarikommisjonen.no/Bane/Bane/Avgitte-rapporter/2020-06?attach=1&pid=SHT-Report-ReportFile#page=5)的双机车、六节 B3 编组和 [B3 尺寸](https://jernbane.net/bo/subpage.php?s=3&t=8070)重建 El 18 两座驾驶室、整流罩、受电弓、转向架、绿车厢窗格与顶部通风，178 m 长。轮对中心连线定车身朝向，按曲线里程运行，23.5 m 车厢节距。线路间隔按 1435 mm 标准轨距，接触网沿弧线设置。车皮装饰及格栅重新设计，未使用任何品牌贴图。列车向 Flåm 行驶，公路小车逆向上行，车速和时刻属推定。
- 低机位近景约第 27.5 秒草地。4K 放大 work/flam/compare/field0.jpg 可见白雏菊花心明显方形，改为弧面花盘和 99 朵螺旋排列的小花，见 seed0.jpg。缩窄草叶，加干尖和随草尖变形的残雨，微抬视线让屋顶离开上边缘。参看 work/cuts/meadow1.mp4 的前四秒和 work/flam/park/0650.png 的同机位验证。按红屋实拍补车棚下的家用车与窗饰。窗内摆设和个别住宅色彩为美术推定。
- 轨道高机位先用 9 个日照投射角和云层偏移测试，再选 4 个太阳方向做云场光线积分，依次在草地、铁路、河口与山崖测透射率。work/study/lights.jpg 与 lights2.jpg 可比。选用从东南照进河谷的光线，新生成全景照明、移动云和投影场 work/flam/parting。坡面有接缝且斜立的三角形顶端被画成了黄草，依据法向改为苔藓和裸岩，陡坡补林下灌木。轨道、田界和院落缺草木，补种低篱、果树和桦林。比较 work/flam/railcar、train3、leaves。照片反推机位前方是临坡林地，增加镜头两旁实建枝干、随风动的细枝与近景散焦。
- 河道远景不是把近景水槽平铺。work/flam/channel 另建一段东西跨度 240 m 的河湾，水格 2880 × 1920，格距约 8.3 cm，按光滑河床回波推算深度和粗砂。初态沿入河与出河切线供水，求解 56 秒预热和 212 帧，表面用双相速度场做小波输运。work/flam/channel/bed.jpg、solution.jpg 可看深度和水流。对照 work/study/riverbanks.jpg、farm.jpg，首版 bend1 河道内堆了过多护岸块石、颜色偏蓝、浪太密，第二版 bend2 收至岸边，水下减亮并调节水纹比例，恢复绿色反光。水情随季节不同，未模拟实测流量。
- Vøringsfossen 西段初版连续 22 秒于 work/cuts/west-v10.mp4，独立检查 work/valley/review-west10.md。按开场栏杆在角度上压过路面、主瀑唇口泛白、右岸缺灰褐色堆石等问题返工。第 16 和 20 版联看图在 work/review/foss16.jpg、west20.jpg。水体第 25 轮专测见 film/falls/README.md。首段 4K 开渲采用 master02，后两段 master01，28 采样上限、快门 0.245 帧。

### 低机位、道口与上游的独立审片和回查，约第 135–185 分钟

- 未参与 Flåm 制作的瀑布水体作者在 work/falls/review 中检查了 192 帧低机位镜头的连续运动、4K 原像素和幼儿园反打实拍。27.5 秒开始的一秒里，Brekkefossen 的白色尖端原本断在画面上沿，下压约 1.2 度，在约 30 秒回到旧轨迹。减小头两秒的横向速度，补上约 0.33 帧的相机运动快门。将窗户所有层绕护墙板外侧压薄 57%，调入反向山谷天光。删去了穿过校园的两片补路，补上木框树皮地、淡色边柱、铁网和门。新样片 gate5 和 work/cuts/yard5，4K 对照 work/flam/compare/pale0.jpg。西坡灌木和瀑布左侧石壁另见 work/valley/west3-shelf.jpg。
- 35.5 秒起的铁路。路中心两棵树和 41.5 秒左侧一棵树栽错位置。按河道和道路边界重新排树。平交道处直接让公路贴地模，导致铁路道面的底部露空，增加承台、砾石垫坡和渐平路面。4K 局部 work/flam/compare/apron0.jpg 仍可见右侧河面整齐的斜波列，另改成限频连续随机场、多速度对流与材质级的小波，见 wake0.jpg。旧版 work/cuts/rail4.mp4 只用于独审，其时尚无新水面和垫坡。
- 41.5 秒河谷长停留。bend3 的左边出现一条横切水面的暗边，延长计算区到 320 × 280 米（3840 × 3360）后，发现横线还有一部分。追查到航照 work/study/finale.jpg，有一座公路桥，DTM 接坡末端却采到了河床高程！已复建进出口的纵断面，随地势加入独立桥台和竖栏，添加草地及门前便道。4K 检查见 work/flam/compare/uptown0.jpg。实景涉及 Flåm 的 Haugen bru（Øvre Brekke），参见 [Peab 的竣工资料](https://peab.no/anlegg/prosjekter-i-anlegg/haugen-bru-aurland/)、[NVE 水文报告的桥梁表](https://webfileservice.nve.no/API/PublishedFiles/Download/201901541/2923991#page=7)。由瀑布水体作者独立调查，摄影位置、指向和视线交会在 work/falls/haugen，桥侧、农舍对岸的反打照片见 refs/falls/haugen/street242.png、west、farm、east210。
- 第二批现场补查含 [沿河向南](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=60.855615,7.111014&heading=146&fov=83&pitch=-3)、[跨铁道反打两栋房](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=60.855352,7.111181&heading=78&fov=100&pitch=-3)、[道口以南](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=60.854779,7.111634&heading=55&fov=100&pitch=-3)、[学校门口反看红屋](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=60.852845,7.111449&heading=212&fov=110&pitch=-3)。来源为 Google Maps 中 Sykkel mafiaen 的全景，画面注明 Aug 2024。只供在本机考证。refs/flam/site 其它位置未取得照片。可辨限速标志、河边依栏柳树、铁丝网、棕木屋天窗、绿杆、校园门外人行标志与铺石过道。
- 约第 172 分钟写好器乐初稿《回弯》，琴弦、竖琴与钢琴来自独立 CC0 音符。按实际起音和基频重新校音，乐谱记录到采样级调度，延迟与空间由多频段早反射和扩散场合成。瀑布从私人录像的 17.706 秒后无说话片段截取，排除开头交谈声，早期混音又加入桦树风声、溪水和车轮等经过选择、滤波与重新编排的 CC0 现场录音。首次全长试听在 26.0 秒附近有一声过强水泡，浮点峰值高出 1.4 dB，转码前另调。

### 第一次全长剪辑至初剪返工，约第 185–245 分钟

- 录音重新调过峰值与空间。按 1、175、349、529、661、853、997 帧入点，首次完成 1,200 帧全长带声预览 work/cuts/cut0.mp4，UTC 18:16 左右，工作开始后约 207 分钟。西段和近水按第一轮原生 4K 缩制，后段是当时的连续样片。首剪片名已上，见 work/review/first-assembly.jpg。两位未参与对应段落制作的审片者分别检看原图、4K 取样及完整划过的影像和声音，记录在 [西段和急流](cut0-west.md) 及 [Flåm 与声画](cut0-east.md)。同一时间我检查地形和建筑反打，并对照运动曲线，镜头入点保留。
- 考证追加 Sykkel mafiaen 的幼儿园、山墙和道口侧后街景，以及 Carsten P 的桥上回望。见 refs/flam/site 中 approach、westside、croft、shed、eave 与 westover 的 url 和 png。另存 [四机位对照](../work/review/reverse11.jpg)。跨桥俯角第一次调机误入桥板下，之后按桥面高程校正。几处街景的拍摄年代和季节不同，只用于核对几何和可辨认的外观。树后、墙后和窗内仍有推定。
- 将低机位、俯瞰和尾镜分开比较云隙程度和太阳在坡上的落点，见 work/review/beam.jpg。低机位保留红山墙上的局部往来光。棚车的反光和外形太像灰盒，按实景替换为红色皮卡，增加弧形前挡、轮拱和镀铬件。挡在路牌前的夹具移回背面。加学校木台阶和门、周边檐板、墙侧小棚、屋外机，细字在枝叶后。重做右上角硬白的伞形花，见 work/review/bud90.jpg。西侧石壁和树冠改至 E 版，[山谷返工](valley-cut0.md) 和 work/valley/second/w2e-650.jpg 为复核依据。
- 铁路远岸原有重复红山墙和齐头屋瓦。实景反打补暗褐色和黄色一层半小屋、老木梯和砖瓦，区分长短边与附房。原先几棵树的树根陷在水里，另一些挡进公路，按河岸和道路边界移到较干处。远方坡脚延伸块石和草丛。道口近端的细暗线为过渡板端，补上碎砾支托。末帧略抬头，去掉下缘可见的屋面尖角。看 work/cuts/rail10.mp4 与 work/review/rail10/0887.jpg。列车首轴过道口约在 37.41 秒，声源距拍摄点约 313 米，原先混音中 37.01 秒即听到第一下短敲，现按传播时间延到 38.32 秒，之后按轴距延续。详见 work/review/independent-east/sync.txt。
- 上游护坡增加桥头背后的落石和树，处理开阔牧场直射光下的地面。河槽第二次计算扩展至 320 × 280 米，12 格每米，利用浅水解的流速做泡沫对流。最显眼的 353 至 355 号石块原像连续的平顶，已旋转劈理并改变周边床面，重新推演 56 秒水流。先看 work/review/torrent20.jpg、delta20.jpg。在水边发现小而密集的锯齿，需继续回查。
- 从工作约第 234、243 分钟起先后对铁路 rail10、低机位 yard11 建立分段快照，启动 4K 重制。每卡按不同区间写独立序列和日志。最后整段复审前都视为候选。

### 河湾、云层、混音与连续放映，约第 245–272 分钟

- 完成草坡与道口的 [反向实景和虚拟机位检查](../work/review/reverse11.jpg)。草坡开头 F661–684 的第二轮原生 UHD 输出按 1080p 连看，见 work/cuts/hedge11.mp4 和 work/review/hedge11。拍摄升高后，近景花苞、伞形花和树篱的反向位移符合前后关系。以原始太阳方向为准，保持移动下的非均匀透光。
- 首剪尾镜对岸 4K 放大，露出硬锯齿。水力解的干湿边界为 1/12 米，但地面回波三角面只有 2 米，原先把无水网格向下折埋时让河床露了出来。现依据水力解同一底面补建小尺度砾石地形，干区藏入相应表面。湿石按河段与落差估算深色湿线。对照 work/review/delta20.jpg、wake110.jpg。岸边白墙基座增添旧灰浆、渗水、通气小窗和落管，车的停放倾角按前后轴与横坡计算。后院细节为推定。对照 cellar0.jpg 与 cellar110.jpg。露头石块上的碎砾有几处堆成石塔，后按河床与原始地形高差剔除错误的散布。
- 对照 [Flåm 上游急流实拍](https://commons.wikimedia.org/wiki/File:Rapids_Flam_River_Norway.jpg)、[教堂附近河湾](https://naturvernforbundet.no/content/uploads/2018/09/MEDIA_FILE_ID_137032__Flamselva-og-Flam-kirke1.jpg-articledisplay.jpg)、车道和林荫河岸，保留水中灰褐反光，收低青绿色。见 refs/flam/lundenrocks/list 与 work/review/rockstudy.jpg。上游与教堂并非本镜机位，主要参考水下颜色、反射和砌石尺度。现在的河槽微波形变驱动脱离浪尖的细水滴，水下气泡浓度沿速度场作二阶回溯。水滴按重力加速度落回局部水面，破碎泡群另随流漂散，生成器 film/flam/breakers.py。第 12 轮 F997、1109、1180 见 work/flam/breakers12。F1109 放大仍有几粒过圆的浮沫，压扁且缩小表面漂浮的小片。
- 新查 6 段 [岩间缓水](https://mixkit.co/free-stock-video/close-up-of-a-rocks-in-a-river-46144/)、[跌水](https://mixkit.co/free-stock-video/water-falls-between-rocks-569/)、[俯看浅水](https://mixkit.co/free-stock-video/close-shot-of-the-water-of-a-flowing-river-44637/)、[溪滩](https://mixkit.co/free-stock-video/flowing-water-between-rocks-in-a-stream-45283/)、[慢镜急流](https://mixkit.co/free-stock-video/agresive-rapids-in-the-river-in-slow-motion-10058/) 和 [浅石涡流](https://mixkit.co/free-stock-video/water-running-down-rocks-in-a-river-45281/) 的公开预览，顺序对应 refs/flam/motion/m1 至 m6。仅作流体现象参照，地点未认定为 Flåm。逐帧解码及运动统计 work/study/motion，重点检视 work/study/m2-ripple.jpg、m5-ripple.jpg、m6-ripple.jpg，观测到撞击水片有近黑的孔隙、亮粒初速度不同而逐渐散落。慢动作不作为速度基准。另看 [Hovsfjorden](https://commons.wikimedia.org/wiki/File:Hovsfjorden.webm) 的缓水反光。部分 Pexels、Pond5 与 Rjukandefossen 播放地址未取得内容，未作为依据。素材均未进入正片。
- 峡谷右壁按高处手机实景作低云测试，见 work/review/rain40.jpg 和 gloam.jpg。v37 原云层过碎，v38 在地平线上方趋平，v39 太厚，v40 与 v41 保留近景亮度并增加远山空气透视。选择有灰蓝云底的 v41。落潭选择 v34，见 work/review/thirdpool.jpg。F342 的白色圆团移向潭面，暗水穿过薄雾，右瀑在两级岩台短暂分股。独审条目对照 notes/cut0-west.md，待二剪复查连续运动。
- 录音第四版收低 F529 后的局部溪声与贴水声约 1.8 至 2 dB，约 25.98 秒另收掉高气泡，保留宽声场。全长分段试听及 18–30 秒连听，测得 −18.0 LUFS，LRA 5.0 LU，真峰值 −3.4 dBTP。三组编码验证后确定关闭播放版 B 帧，见 [周期性锐度测试](codec.md)。

### 急流二次打磨和步行选景，约第 272–307 分钟

- 近水 shot 4。原生 4K 看河石 F572 和 F606–611，若干乳白色浪头几乎填满了水面突起的整张表面。保留首次流动解和石块，在破碎浪尖里留下穿透的深色水隙，使随流运输的泡膜沿小尺度涡团分散。参见 [两版近景](../work/review/froth7.jpg)、[连续试片](../work/cuts/rill7.mp4) 与 work/review/rill7。river7 采用 rill7 源码快照，30 采样，沿同一 16 × 10.667 米模拟段运动。岸石特写依 Flåmselvi 的岸料、反光、坡降与流态组合，个别砾石没有测量坐标。
- 为取得真正的步行视差，把相机移至 Lunden 的 Flåmsdalsvegen。核对半米间距的道路栅格、原始中心线和宅基地，再看向北走和反向走时红色山墙、车棚和篱笆怎么移动。最初 21 个试拍视向保留在 [walk.py](../film/flam/walk.py) 与 work/flam/foot0、foot1。沿路北行，抬头向西看，先让背景瀑布落在左侧画外。朝南走的另一条路线在揭示前遮挡较重，雨棚也挡住一部分水流。
- 新取得 [车道前向北](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=60.852365,7.111663&heading=311&fov=83&pitch=-3)、[车棚侧向](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=60.852454,7.111617&heading=268&fov=91&pitch=-3)、[正对红屋南侧](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=60.852543,7.111571&heading=299&fov=91&pitch=-3)、[对望东侧](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=60.852632,7.111526&heading=260&fov=84&pitch=-3) 和 [沿路向南](https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=60.852543,7.111571&heading=221&fov=86&pitch=-3) 街景。Sykkel mafiaen 署名，显示拍摄于 2024 年 8 月。谷歌地图请求坐标会吸附到现有全景，精确摄影站用多视向遮挡和建筑外缘反推。存于 refs/flam/site 的 north220、west230、porch、across、south240。同组 north210、west205、west220 亦已实看。空白全景没有用于核查。
- 现场另有 [自 Brekkefossen 回望谷地的照片及近河步道记录](https://glimpse-of-freedom.de/brekkefossen-wasserfalm-flam/)，含反向云雾、林线、河床宽度与村道，并对照 [铁路一侧红屋照片](https://res.cloudinary.com/fjordtours/image/upload/w_auto/dpr_auto/c_fill/f_auto/q_auto/c_limit%2Cw_3840/v1/norway/transportation/scenic-train-rides/the-flam-railway/red-house?_a=BAVMn6B00)。三组图见 work/study/glimpse.jpg、school_hill.jpg、upstream2.jpg。各原始网址见 refs/flam 下同名子目录的 list。高原新查 [逆望 Fossli 的双瀑](https://res.cloudinary.com/gofjords-com/images/w_1024%2Ch_640%2Cc_scale/f_auto%2Cq_auto%3Aeco/v1697010719/Experiences/GoFjords/Sightseeing/Voringsfossen%20Express/V%C3%B8ringsfossen-waterfall-Fossli-hotel-M%C3%A5b%C3%B8dalen-valley-3/V%C3%B8ringsfossen-waterfall-Fossli-hotel-M%C3%A5b%C3%B8dalen-valley-3.jpg) 和 [岩台下散开的雾](https://inafarawayland.com/wp-content/uploads/2022/11/Voringsfossen-1-768x511.jpg)，含季节与来水不同的变体，拼图 work/study/ledge80.jpg。

### 把步行和气流放在同一时间线上，约第 307–332 分钟

- F721–872 候选。视点从当地场景 (105.38, 216.76, 13.47) 走到 (103.56, 224.54, 13.40)，水平路程约 8.04 米，平均每秒 1.28 米。用高程加 9.4 厘米近似路面，全段 152 个点均在铺装内，视点距路面约 1.55–1.62 米。焦距 24.32 毫米，以步态相位控制轻微的横向重心转移和上下起落。横摇中段减低角速度峰值。先看道路和房屋，向西逐渐看见流水后再看山顶。完整的花草与步行方案占 212 帧，从列车镜头的开头借 20 帧，过道口、声音与片尾仍保持原时码。
- foot2 的树篱转角有缺口，车道西侧未铺的两米空带比实景宽，露台偏窄，朝南侧山墙的挂板拼接不明显。补露台护板、支撑与座椅，重排树篱、毛边与路肩草，修正杉板搭接面的角度，调山墙宽度与檐高。车道增加不同粗细的集料和修补痕迹，路旁停车处单设铺面。标志、灌木和停车位置按行走视角复查。小棚、门廊座椅、房屋内部、车辆款型等推定成分仍多。
- foot3 中直接逐光线追踪的玻璃在转动中出现白色噪点。现在从朝东和朝南的两面外墙，各自向外拍摄一张高动态范围的三维反射环境，按玻璃实际法线、反射角与菲涅耳项查询，叠加窗内褶皱织物与白色折帘。这两张反射环境由 [returns.py](../film/flam/returns.py) 在虚拟谷中拍摄，无实拍底片。返看 foot4 的 F729、808、872 和 foot5 的两个入点。用于最终步行取景的是折中光照试验第 5 组，太阳和天光保持一致方向。
- 红屋花草从旧逐顶点平移换成沿叶身积分的 [风载弯曲和阻尼响应](breeze.md)。对比首版风动与新方案的弧长、根部位移、花序完整性及露珠附着，另做乱序跳帧、全密度 Blender 与独立数值积分核对。近花支线保留 60 帧，微抬后转向路边。预演时上沿切了屋顶，随后上抬约两度，屋顶和山体一起留在景深之外。尾镜独立变形草叶起幅仍占约 8%，故安排整镜重渲，沿用新版气流。河面在高含气的波峰略增加透水孔与细沫的对比。
- 拟音按 24 格镜头的实际相位求每个落脚时刻。脚步垫在叶声和弦乐下，用 [Rudmer_Rotteveel 的砂面脚步](https://freesound.org/people/Rudmer_Rotteveel/sounds/316919/) 和 [Sadiquecat 的小径脚步](https://freesound.org/people/Sadiquecat/sounds/802067/) 逐个截取，校准重心交替、衣料摩擦感、鞋底沙砾和远处回声。第一版脆响略重，第二轮收低瞬态，分三档试听，预选 work/score/walk1.wav。录音是 CC0 实地拟音素材，地点无关。第一版整片声音和分轨保存在 work/score/v4。

### 走向红屋，约第 333–375 分钟

- 用相同的河石入点和河岸出点，将 F613–1032 另剪成两部 17.5 秒的带声小样。分别是[从草丛连续升起](../work/cuts/dolly.mp4)及[走进村里](../work/cuts/steps.mp4)，另有[同步对照](../work/cuts/two-ways.mp4)。两版各逐帧解码 420 张，剪点分别为三处和四处，检查了连续光流、起音及听感。个人选择后一版。屋子从远处的红色色块变成有光、有倒影、能辨出窗内物件的家，抬眼时山谷才展开。听得到靠近屋子时的鞋底声，渐弱处节拍与列车滚动声交叠。保留第二轮的中等脚步响度。结论与[未参与村道制作的独立审片](route-review.md)相同。
- 对照新增的[路面](../refs/flam/site/slab.png)、[院子](../refs/flam/site/terrace.png)、[过街方向](../refs/flam/site/stepdown.png)、[校门](../refs/flam/site/daycare.png)和[停车区](../refs/flam/site/parking.png)，均属 Sykkel mafiaen 在 Google Maps 提供的全景，原站链接见同名 .url。doorsouth 未取得画面，不作为证据。上一个步行版本在 x=95.82 的铺砖位置偏西约 1.71 米。重建后的减速带在 (97.5267,252.137)，与道路方向垂直，坡面延续路拱，两侧补斑驳的棋格和停车位小岛，井盖接上沥青封缝。车位与轮胎落地点、路面新旧层的粗粒和水痕比原来更接近路口实拍。三轮路面局部在 work/patio/drive17、drive18、drive19。
- 原来的花间仰角使画面上沿提前出现一条白色瀑尾。更换 60 帧的整条取景曲线，降低并缓和升起时的俯仰，三张小样见 work/patio/buds17。这样仍能先见到完整屋脊。步行时，白瀑从约 F779 开始进入左缘。两镜之间省略约 26 米路程。
- [树篱](../work/privet/README.md)改了三轮。树墙外新增根部地缝、枝丫和幼梢，根部锚定，叶丛从根部的深绿到梢头的嫩黄逐级改变。另按实路东边界播种短草，独立草叶使用近景气流模型。修正几朵粉花出现在硬路面的问题。露台改了椅背、蓝椅、桌沿和支撑，红挂板压深，处理了通风口、排水管、烟囱罩和屋面接合。窗面调整透射率，山墙内窗帘分开错位，加入密封条和微弯曲的双重反射。按低层窗看出去的近物深度做视差校正。七片玻璃各取 25 条光线验算两个镜头的全部 212 帧，均落在反向三维机位的取景范围，见 work/veranda/coverage.csv。窗景虽按视线变化，远景光照和植被取反拍那一刻。
- 沃林瀑布的近栏和上游另查 [Per Berntsen 的栏杆照片](https://perberntsen.com/_commercial/voring-2016/voring_137.jpg)、[区域侧上方](https://www.geilo.com/sites/cb_geilodev/files/styles/slide_large/http/images.citybreak.com/9838944.jpeg.webp?itok=FKk7jlnw)和[回望步道](https://perberntsen.com/_commercial/voring-2018/voring_391.jpg)。资料存于 refs/foss/platform-aspect。原片从 20 到 45 秒的山坳、岩台和双水束，对照近栏的不同俯角看，更能确认右侧峡壁与下游的高低关系。
- 西段正式重渲采用 [master06](../film/foss/README.md)，即东面剥落岩壁、峡谷高原与河槽第 51 轮、坡草弯折第 52 轮和[双瀑第 39 轮](../film/falls/README.md)。230 个文件校验记录为 work/foss/archive/master06/manifest.sha256。[全片西段几何跳帧复算](../work/foss/granite/report-master06)通过。连续局部测试主水束横向及纵向预估位移每帧 10.33、2.21 像素，实测 10.29、2.19 像素。该项只看速度投影，不能由此推断现场水流量。

### 光线和声音的两次转场，约第 375–435 分钟

- 回看[侧面岩台](https://www.perberntsen.com/_commercial/voring-2018/voring_301.jpg)和[双瀑与谷底](https://media.snl.no/media/286408/standard_compressed_v%C3%B8ringsfossen.jpg)。[同组照片](../work/study/grey-ledge.jpg)里，云底有厚薄，湿岩比裸露的岩台暗很多，隔谷的草地还留着天光。相比之下，[弗洛姆夏季逆光](../work/study/june-sun.jpg)里第 5 张的叶片亮到接近浅黄，背阴坡却带着深蓝。各图来源逐个保留在 [grey-ledge](../refs/foss/grey-ledge/list) 和 [june-sun](../refs/flam/june-sun/list)。按这些明暗关系改了两轮调色，保留过云后的零散阳光。
- 第一轮从第 4 版调色继续，在同一套 AgX 显示变换之上分别收拢湿石、红屋附近的绿、远处山影与雨后天空。列车高光保留天光的颜色。第二轮模拟渐变滤镜，在首镜走下坡时放开，第三镜离开峡底时渐入，尾镜始终控制云后的光。处理在字幕和渐隐之前。看片时同时比较无滤镜、轻、重三档，例见[高原](../work/finish/density/cloud29.jpg)、[抬头](../work/finish/density/cloud528.jpg)、[河湾](../work/finish/density/cloud997.jpg)和[片尾](../work/finish/density/cloud1129.jpg)。
- 初剪后分别从[近栏](approach.md)、[离开河谷](depart.md)、[环境声与音乐](listen.md)复查。混音的第一处问题在 22–27 秒，个别水泡过近。试将石滩后的水底声留长，改动窄溪素材的距离。盲评倾向让石头后方仍能听见整片水的版本。实听原片中水击岩壁的低频与身边风声，调整曲中的低弦与环境声线条。原声音、音乐、脚步都从同一条 48 kHz 时间线截取和复验。
- 发布文件的可读性单独试验。对照逐帧母版的运动细节，发现带 B 帧的放映编码在细草和树叶上有周期性变化。两个尺寸都改用没有 B 帧的方式。见[编码试验](codec.md)。这次选择使文件略大。

### 抬头、雾与水流，约第 435–480 分钟

- [全片试片](../work/cuts/projection.mp4)将新版第一镜、急流、列车与片尾接上已完成的上一轮底片。未参与画面制作的[观众审查](projection.md)明确指出约 30–33 秒视线被房屋截住，注意力回到山上过慢。对比 [4 种仰拍](../work/review/glance-fold.jpg)，选择 raise。沿原来的 8.043 米路程，自 F765 平滑增加约 5.6 度左转、4.6 度上仰。到片段结束，方位角约 −87.53 度，仰角约 18.95 度，仍能见到屋檐。测得最大角速度约每秒 11.79 度及 6.57 度，见[轨迹复算](../work/ascend/trajectory.log)。没有加快脚步来迁就切点。早先完成的 F721–750 沿用相同的路面、镜位、步态、光线与快门。镜头后段用 walk23 重拍。
- 沿街北望时约两公里外的山坡曾被过大的树冠盖住。按村道反向全景和高处照片把 16 米高程采样细化为 2 米，补回路灯上方的石坎和沟槽，局部重排桦树与灌木。[北坡记录](../work/foothill/README.md)包含遮挡范围、复算与实景来源。这里的追加几何保存在 walk23 的 valley 文件夹内。
- 改用[第七版混音](../film/score/README.md)，在环境声中加入 [Auxide_Audio 的山间流水](https://freesound.org/people/Auxide_Audio/sounds/588180/)，稀释显眼的气泡声。约 37.6–39.7 秒的远车机件在高频收低，到切走前恢复。逐帧核对脚步声与视点的微小起落。
- 正式西段底片基础为 master06。[后岸 V6](../work/seam/README.md)把黏在苔面上的白水换成有引流沟、碎石和暗水的岸线，新增受重力驱动的飞沫。按主水束的下冲、谷底雾层的变化及右支露岩情况，另做[支瀑 V4](../work/chute/README.md)，用嵌入岩壁的 12 块湿岩分开水束，在转弯处留下较细的水股与反弹雨点。高原山头使用[远山 V3](../work/fell/README.md)，补入实测山脊的 172,674 个顶点与 3,816 个收口三角面，抑制等宽圆点状的高处林线。
- 三处都使用原本体重新渲染，不把参考照片合成到影片。逐帧投影的几何范围之外，实际出片片边留 144 像素或一直到画框。新几何外的 48 像素仍取补拍值，再在两次曝光中内容相同的 80 像素内做余弦过渡。分 423、219 和 131 次局部曝光。连续整片只算 528 帧。第一次拿到升格检查用的原生局部后，做了[五倍差分](../work/review/shore-delta.jpg)和[前后对照](../work/review/shore-print.jpg)。镜头外的光线仍可能影响画框内的反射，故在离开画面的帧号另查残留。

### 最后一次调色与街道修订，约第 480–520 分钟

- 重新对照原片第 32、41 秒，落潭后面的暗石和浅水挤在一个窄亮度范围。用既有第六版和两个提亮幅度做实拍四格对比，[瀑口](../work/finish/dawn/0175.jpg)、[潭心](../work/finish/dawn/0342.jpg)、[峡谷](../work/finish/dawn/0415.jpg)以及[远眺](../work/finish/dawn/0528.jpg)。左上为实拍，右上为第六版，下方为两档方案。较重的一档让高原发白，湿石也失去了黑亮的深度。选用接近左下方的版本，在深潭处范围最大，越栏前和镜头离开谷底时收回。
- [长版分屏](../work/cuts/dawn.mp4)和[接到急流](../work/cuts/dawn-tail.mp4)逐格重合，声音用第七版。F348 转向 F349 时两种亮度校正量的全帧平均差改变约 0.97 灰阶，接缝之外的变化缓慢。另请此前看过全片的审片者独立比较，建议相同。[第七版调色](../film/finish/skylight.py)应用于 F1–528，后半沿用第六版。与相机布光的关系按影调和景深设计，不能从亮度反推现场辐照度。
- [近水到村道的独审](passage.md)看出了安全岛横向黑缝、白车尾柱生硬的问题。回看[过街视角](../refs/flam/site/parking.png)后，从相同的主机位重做白色掀背、灰色旅行车、车体圆角与轮拱、车玻璃及地面接触。安全岛补齐两侧石缘，移走共面的几何。第一次补拍时白车的深色后窗接住整块白光，第二版修正。最终[局部补拍](../work/parking/README.md)完整覆盖 F721–763，含主光投影及快门扫过的边缘。所有 43 次曝光均为原尺寸同场地、34 采样的 CPU Cycles 结果。F736 与 F737 间恢复过一次分段渲染。按原机位投影检查车和安全岛跨帧运动。F763 只保留离画前的余量。
- 草坡首尾两张的个别近草比相邻帧清楚，原因包括镜头曲线在边界处放慢，曝光期间的位移变小。两张都在剪点。连续画面没有明暗闪跳，也没有让近花抢走下一镜的视线。保留现有焦点、快门和切点。修剪树篱的叶子在背风处只有小幅运动。远处树木的枝冠大多保持静止。
- 末轮补查了[从酒店背面俯看右支瀑与岩台](https://en.visitbergen.com/dbimgs/Voringsfossen-parking.jpg)、[上游近垂直航拍](https://nqs.1cdn.vn/2023/12/06/i.ex-cdn.com-chatluongvacuocsong.vn-files-content-2023-12-06-_cau-vringsfossen-na-uy-3-1604.jpg)、[Lunden 站台](https://www.banenor.no/siteassets/bane-nor-sf/stasjonssider-felles-innhold/bilder-av-stasjoner/-l-/lunden-stasjon-foto-bane-nor.jpeg)和[同一处铁路在较低角度的转弯](https://en.visitbergen.com/imageresizer/?action=ContentImageLimitSize&image=%2Fdbimgs%2Fflam-train.jpg)。照片见[峡谷反向](../work/study/reverse-pass.jpg)和[铁路补查](../work/study/rail-final.jpg)，缺图处不作证据。铁路远景屋群的具体外形和朝向有推定。正片保留较高机位，近景枝叶遮着一点车顶，线路、堤岸、道路三条曲线仍能分辨。
- 后期用 print.json 作为唯一交付剪辑表，配合 STYLE=7、HEAD=0 和 mix7.wav。另存上版 final.json 供复查差异。复核先比较未调色的原大几何区域，再以同一调色重做改动前的 4K 帧，从有损编码的母版中量取对应区域，排除误用早版。程序见 [printcheck.py](../tools/printcheck.py)。

### 完整带声复验与定版，约第 520 分钟起

把所有补拍和新的抬头轨迹接回[最后一次完整试片](../work/cuts/print.mp4)。[全片画面序列与运动量](../work/review/print/)按 24 fps 解码，每八帧取一张排成十页。看完这十页，又按四段各 12.5 秒听完片中声音，复看落点、急流、红屋和河湾大图。交叉复查分别见[全片](final-art.md)、[前段](final-west.md)和[后段](final-east.md)。试片声音为 AAC，原速 50 秒。另留初剪、场景修改的中间版本和升雾、光线、步行各次选择的记录。

我把向下和向上两次转头留给了两处瀑布。高原一开始可以沿着栏杆望到道路，看到河床时才知道崖壁有多陡。双瀑后移出落点，让目光沿着谷底水道离开。这条远处的细河在剪辑点一下子到了脚边，近岸的声音先到。草丛外能看到红房子，走到跟前再认出它。转过树篱时，白水从左边进来，窗户里的天空也跟着转亮。绿车只在远处出现，较小的屏幕上未必能辨出涂色。最后把时间还给河岸，保留鸟鸣和水声。

实拍与合成的主要差异仍在落潭水雾、路旁绿篱和远处冠层。两股升雾方向偏近，形态比原片规整，正常看片时水束仍在前景，落点后能分清潭面、碎石和河道。保留这次雾的透明度。红屋前路面与篱边过于整洁，车辆玻璃的反射比临街的屋窗简单。远景房屋背面、局部山石、树种和当时光线含推定。植被和水面采用分尺度的模型，细节与当日实景不能逐物对齐。

[同帧对照](../work/review/details7.jpg)左旧右新。可在[实景对照页](实景对照.html)逐组查看原视频帧、不同方位照片和 4K 调色图。第 8 组对照原片 32 秒与 F415，第 14 组可查道路与停车位。浏览器中分别核验了这两处。打开九个 Blender 场景的检查均在另一个进程中完成，含 CPU 试渲。定版前重新按 SHA-256 通读核对了 1,637 个复建输入文件。

合并 ProRes 时，复制视频流的日志省略了编码进度里的帧数，第一次出片在检查处停止。复核文件完整性后，将两处复制视频流的检查改为直接清点视频包，再由八段重合一次。母版与两种放映编码的读回、逐帧时间、声画同步和补拍核对见[交付复验](验收.md)。
