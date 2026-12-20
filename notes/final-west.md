# Vøringsfossen 补拍合版独审

2026 年 12 月 19 日 UTC。此次核对 F87–426 的画面，按每秒 24 帧计，F1 对应 00:00:00。**建议保留现版。** 两处切点都能读出水流方向和落差，主瀑后岸、右支石槽补拍已进入合版。未见补片方框、单帧白边、逆流或定格。前一轮关于落潭、视差和声画的记录见[独审笔记](approach.md)。

## 重点复查

| 全片时码与帧号 | 实看结果 |
|---|---|
| 00:03:14–00:05:10，F87–131 | [扶栏揭开瀑唇](../work/review/west-verification/reveal.jpg)。镜头越过栏杆，钢索后白水逐渐显露，左上坡面退出时没有方形亮度变化。 |
| 00:05:11–00:07:05，F132–174 | [主岸新旧](../work/review/west-verification/insert-132.jpg) 和[右支新旧](../work/review/west-verification/spray-174.jpg) 均为左 west2、右 west3。[右支前段](../work/review/west-verification/branch132.jpg)及[末段](../work/review/west-verification/branch156.jpg) 中，水束渐宽，绕台阶的黑石后再合流。F165–174 扣除邻近岩纹移动，1080p 亮水纹理每帧位移中位数为向左 3.65、向下 2.81 像素。 |
| 00:07:03–00:07:09，F172–178 | [切入主瀑](../work/review/west-verification/cut171.jpg) 时，两块靠岸石头和右方河弯便于认出位置。F175 [前后对比](../work/review/west-verification/insert-175.jpg) 上旧下新。4K [原大读回](../work/review/west-verification/pro-native175.jpg) 中，水边露出湿岩与暗水，飞滴随[迎水浪头](../work/review/west-verification/pro-shores.jpg) 起伏，岸线没有再出现白色直角。 |
| 00:10:13–00:10:23，F254–264 | [连续读回左上角](../work/review/west-verification/pro-exit.jpg)。上游逐渐移出，石头、飞白与青水没有忽隐忽现。F263 仍有补片，F264 已完全回到原有 4K 帧。 |
| 00:14:11–00:15:11，F348–372 | [从落潭切回双瀑](../work/review/west-verification/cut345.jpg)，切前、切后相邻两对画面位移中位数约 0.17、0.15 像素。落点从下方偏右切到下方偏左，主水柱保持向右下，河弯重新出现。右支[暗石分流](../work/review/west-verification/spray-349.jpg) 清楚。[4K 取样区](../work/review/west-verification/flow349.jpg) 内，扣除岩壁的位移后，23 对相邻帧的亮水纹理均向左下移动。 |
| 00:15:12–00:17:17，F373–426 | [逐渐展开](../work/review/west-verification/widen.jpg) 后，F415 [右支](../work/review/west-verification/spray-415.jpg) 露出一小段黑石尖，水绕着石尖向外溅出。[连续局部](../work/review/west-verification/fall415.jpg) 里没有脱离岩面的突跳。[主岸](../work/review/west-verification/insert-415.jpg) 的湿岩把外侧整条白浪打断。 |

[原录像与调色图](../work/review/west-verification/direct.jpg)、[回到双瀑后的对应画面](../work/review/west-verification/wide.jpg) 均为左实拍、右重建。原片是 HLG 映射至 SDR 的本地截图，视角和曝光有差异。重建对右岸节理的刻画更深，落点处的两股升雾比实拍更齐，实拍横向喷雾较亮。正常画幅下，双瀑、碎石滩和向远处收窄的河道仍可区分。

## 检查方法与边界

- 逐帧比较 3840 × 2160 的 16 位 west2、west3 及直接补拍。每个投影框向外扩 48 像素以内，合版与对应的 insert、spray、mount 图逐值一致。距各框至少 128 像素之外，合版与原版逐值一致。F264–348 沿用原版。光流只表示屏幕上的亮度纹理移动。
- 逐帧解码 F175–348 的 4K ProRes HQ 共 174 帧，按 BT.709 转换、面积缩至 1920 × 1080，与 print 相同帧的 8 位灰度比较。平均绝对差 0.52 级，最大单帧均差 0.75 级。这是两种尺寸的对照，缩放和颜色采样都会影响结果。原大落潭见 [F342](../work/review/west-verification/pro-native342.jpg)。
- 在项目根目录执行 `nice -n 12 bash work/review/west-verification/check.sh` 可复建[证据与测量汇总](../work/review/west-verification/summary.txt)。仅用本地 CPU，参考图仅限项目内查看。本轮没有复查音频、第一镜前段、第三镜后段以及全片最终编码。

## 带声全片复核

12 月 19 日 23:46 UTC 再查本地 `work/cuts/print.mp4`，全长 50 秒。**建议通过。** 本轮另核对 F1–86 和 F427–528 的 4K 原图，按前述 48 与 128 像素的界限检查，补片内部与外侧均符合预期。

- [开头](../work/review/west-verification/proof1.jpg)到[栏杆转角](../work/review/west-verification/proof49.jpg)，近草、步道、扶栏先后掠过，远山移动较缓，栏后白水逐渐清晰。对照[同地原片](../work/review/west-verification/bookends.jpg)，重建中的平台和栏杆占幅更大，山色偏冷浅。左右图按地貌配对，未对齐镜位和时间。
- [F427 起](../work/review/west-verification/proof427.jpg)主瀑退到左下方，[F475 起](../work/review/west-verification/proof475.jpg)视线逐渐落到谷底河弯。右侧红褐岩带较实拍突出，侧瀑上段略直。[退出过程](../work/review/west-verification/chute-exit.jpg)未见喷雾突然截断。
- [F528 到 F529](../work/review/west-verification/cut-529.jpg) 是画面变化最大的一剪。上一镜末尾运镜放缓，下一镜白浪从石后涌起，[连续画面](../work/review/west-verification/proof523.jpg)仍能循水看过去。完整听完并复听 19–31 秒，远瀑和弦乐收低，近水声稍早进入。21.50 秒和 22.25 秒起各取四分之一秒，3–9 kHz 频带能量上升约 9 dB。保留现有衔接。后段脚步、车声与环境声层次可辨，[片名](../work/review/west-verification/frame1108.jpg)落在明亮云隙，片末音画收束平顺。

[逐帧检测](../work/review/west-verification/complete.csv)覆盖 1,200 帧，整片每半秒看一帧，另逐帧看首段和双瀑尾段缩图。相邻灰度变化最大的七处与七个剪辑点一致，只有最后两帧同黑。[抽样读回](../work/review/west-verification/front.log)的 30 帧与同尺寸调色图灰度平均绝对差为 0.85–1.75 级。[响度](../work/review/west-verification/print.log)为 −18.0 LUFS，真峰值 −3.4 dBTP。解码音频与 mix7 的[十一组两秒窗](../work/review/west-verification/sync.txt)左声道互相关峰均在零样本偏移，未测到编码引入的错位。在项目根目录执行 `nice -n 12 bash work/review/west-verification/front.sh` 可重做本轮检测。
