# 观看、校验与复建

## 下载仓库后可以直接做的事

- 根目录的 [MP4](Impressions-of-Norway.mp4) 为 1080p 直看版。[高码率放映页](cinema/Watch-HD.html)也可直接打开，选择本地六个分卷即可离线播放或保存。命令行可运行 `python3 tools/assemble.py`。
- [河谷手记](Norway-Walk.html)将 18 张图和解说嵌入单个 HTML 文件。[stills](stills/) 中的 JPEG 保留 3840 × 2160 的尺寸，文件名是对应的帧号。每张取自母版编码前的调色结果。
- [MIDI](music/On-the-Verge.mid) 和 [CSV](music/On-the-Verge.csv) 记录《回弯》的音符。演奏的实际音色和声场取决于[采样清单](music/samples.json)、[编曲](film/score/on_the_verge.py)和[声场程序](film/score/studio.py)。
- 在项目根目录运行 `sha256sum -c SHA256SUMS` 可校验影片、分卷、静帧、导览、乐谱及归档。

## 动画与声音工程

[film](film/) 含三维场景、声轨与后期的开发代码。[print.json](film/finish/print.json) 是定版剪辑表。[源码快照](project/Norway-Sources.tar.gz)保留每个镜头实际采用的脚本、版本记录、补拍投影表及三份局部几何数据。每个镜头有各自的定版时间，重拍时应使用快照中的对应版本。为保留原工作树，建议在单独的空目录解包查看。

公开仓库没有打包软件环境、数十 GB 的渲染与模拟缓存、第三方原始模型和贴图、本地底片或实景研究档案。仅克隆仓库不能一键重渲整片。[依赖清单](project/inputs.sha256)用来核验制作工作树的本地文件。[复建记录](notes/复建.md)解释各个拍摄快照、复渲顺序与合版方法。笔记中以 work、refs、dist 开头的路径和实景对照页仅在原工作树内可用。

## 在原制作工作树里重做公开版

本地 [放映页](dist/index.html)、[实景对照](notes/实景对照.html)及[母版验收](notes/验收.md)保留了制作版的声音和画面。公开编码只映射其视频流。新声音由 [public.py](film/score/public.py) 在 work/github 中重混，九项 CC0 拟音源与原始乐谱为输入。远处的水底声用山河录音和三段不同频谱的合成噪声制作。公开混音不读取旅行录音。

在已备有 4K 母版、独立配乐、CC0 素材和本机运行环境时，以下命令从母版重编两个版本。它们按顺序共用中间文件，结果写到 work/github，不改动母版。

```bash
source tools/env.sh
tools/web-film.sh
HD=1 tools/web-film.sh
```

[导览生成脚本](tools/web-stills.py)使用 Pillow 与 fontTools 生成剧照、六格路线图、单文件导览和两份网页使用的字体子集。脚本会更新仓库中的发布文件。侧重运动、光线和收音的历次比较见[制作笔记](notes/production.md)与[交叉审片](notes/final-art.md)。
