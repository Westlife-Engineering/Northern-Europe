# 挪威印象 · 高码率版

[下载放映页](https://raw.githubusercontent.com/Westlife-Engineering/Northern-Europe/main/cinema/Watch-HD.html)后用浏览器打开。选择从 GitHub 载入即可播放和保存。网络受限时也可以下载完整仓库，在本地打开同一个 HTML 文件，选择本目录中的 reel-00 到 reel-05。合并在浏览器内进行。

这些文件是一条连续 MP4 的六个字节分卷，单个分卷无法独立播放。合并后的文件是 94,044,806 字节，1920 × 1080，H.264，24 fps，AAC 立体声。放映页和以下脚本都会检查完整文件的 SHA-256。无需 FFmpeg。

在仓库根目录用 Python 3.8 或更新版本运行

```bash
python3 tools/assemble.py
```

得到 `Impressions-of-Norway-HD.mp4`。如果已经有同名文件，程序只核验，不覆盖。Windows 上也可用 `py tools/assemble.py`。

```text
a4332d536a3a3ac29b69854c0657539479228d4e3623274b0fa30b36ce7a65d4  Impressions-of-Norway-HD.mp4
```
