# Flåmsdalen 首剪返修 · Brekkefossen 西坡

2026 年 12 月 19 日 18:49 UTC 合入 E 版。18:51 UTC 完成 4K 局部抽检。首版备份位于 `work/takes/baseline6`。

红屋后方的窄坡和 Brekkefossen 下缘以 Fjord Tours 的 [Flåmsbana 西向照片](../refs/flam/houses/p5.jpg) 作位置和色调对照。原地址见 [第 5 行](../refs/flam/houses/list)，著作权归原权利人，未取得再分发许可。本地对照页使用其缩略图，渲染时未加载此照片。

- [同机位三图](../work/valley/second/w2e-650.jpg) 由上至下为实拍、旧版预览、返修 E 版。F650 是对照镜位，正片 F650 仍属河流段。视点在本地坐标 (141.05, 233.46, 14.86)，焦距 41 毫米。实拍按 16∶9 居中裁切。左下林区颜色更接近实拍，右上岩壁明暗和树冠细节仍有偏差。两次试渲所用的植被密度和采样数不同。
- A 版林地开口被灌木遮住，B 版收回草坡边界并加入五种不同的多干桦树。C 版右上崖面分层过密，D 版采用更少、更薄的石片，局部恢复黄绿草斑。E 版在三块向上的岩面补入高低不同的树冠，遮住白水下缘，向右连接阴湿的林带。[D、E 并排](../work/valley/second/bank-w2e.png) 使用相同的 1792 像素宽度、14 次采样和完整林地密度。
- 改动位于 west.py、forest.py、blend.py。岩台和幼树直接锚在已位移的三角面上，使用原地形缓存。首版与本次版本在局部区域外的 608,212 个树木实例逐值相同，见 [范围复核](../work/valley/second/bounds-e.txt)。另对列车和片尾的起止镜位做了投影排查，未见新树或改色坡面进入画框。
- 本轮首剪的瀑布与近河独审意见另见 [cut0-west.md](../notes/cut0-west.md)。

从工程根目录复验。先核查设备占用，将示例的 4 换成闲置卡。输出选新目录可保留旧样本。

```bash
source tools/env.sh
nvidia-smi
CUDA_VISIBLE_DEVICES=4 OPENBLAS_NUM_THREADS=1 tools/render.sh -t 4 -P film/flam/main.py -- --frames 650,815,740 --width 1792 --samples 14 --quality final --out work/valley/recheck
py312 work/valley/second/panels.py Photo w2v1 recheck
py312 work/valley/second/quiet.py recheck
CUDA_VISIBLE_DEVICES=4 OPENBLAS_NUM_THREADS=1 tools/render.sh -t 4 -P work/valley/second/full.py -- --frames 815,816,817,818 --width 3840 --samples 14 --quality final --out work/valley/recheck-full
```

[合入后连续四帧](../work/valley/second/w2full-frames.png) 依次为 F815、816、817、818，从 4K 镜头的 2031 × 937 区域截取，未缩放。以左下岩台为运动参照，三组邻帧中，新树冠纵向残差绝对值约 0.06–0.10 像素，主瀑取样区相对向下约 0.48–0.55 像素。仅表明该局部的遮挡与水流方向稳定，仍需随长片复核。见 [光流测量](../work/valley/second/w2full-motion.txt)。可用 `py312 work/valley/second/verify.py recheck-full` 对新窗口复测。
