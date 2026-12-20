"""Compose the local verification sheet from decoded releases. Run after check-print.sh."""
from pathlib import Path
import json
here=Path('work/review/readback')
release=Path('work/finish/release')
def read(name):
    return json.loads((here/(name+'.json')).read_text())
files=[('4K-ProRes.mov','4K ProRes 422 HQ','10 位 4∶2∶2','PCM 24 位'),
       ('4K-HEVC.mp4','4K HEVC Main 10','10 位 4∶2∶0','AAC'),
       ('1080p.mp4','1080p AVC High','8 位 4∶2∶0','AAC')]
rows=[]
for key,title,depth,audio in files:
    o=read(key)
    if key.endswith('.mov'):assert len(o['checked_packets'])==64
    info=o[key]
    real='Impressions-of-Norway_'+key
    assert info['size']==(release/real).stat().st_size
    s=info['audio']
    p=info['picture']
    assert p['cuts']==[175,349,529,661,721,873,997]
    assert all(f>=1198 for f in p['identical'])
    assert not any(s['shifts']) and s['sample_pairs']==2400000
    rows.append(f"| [{title}](../dist/{real}) | {depth} | {audio} | {info['size']/1e6:,.1f} MB | {s['LUFS']:.1f} | {s['true_peak']:.1f} | [{p['mean_diff']:.2f}](../work/review/readback/{key}.json) |")
samples=read('stills-0001')
assert len(samples)==18
regions=[]
for key,title in [('highland','高原远山'),('banks','主瀑上游接岸'),('branch','右侧支瀑'),('kerb','车身与路缘')]:
    f,x=max(((a['frame'],a[key]) for a in samples if 'old_error' in a.get(key,{})),key=lambda t:t[1]['changed_pixels'])
    regions.append(f"| {title} | [{f:04d}](../dist/frames/{f:04d}.png) | {x['changed_pixels']:,} | {x['old_error']:.2f} | {x['new_error']:.2f} |")
note="""# 《挪威印象》交付复验

[放映页](../dist/index.html)　·　[完整试片](../work/cuts/print.mp4)　·　[全片审片](final-art.md)　·　[峡谷复查](final-west.md)　·　[弗洛姆复查](final-east.md)　·　[实景对照](实景对照.html)

## 从文件读回

三份影片均为 50 秒，24 fps，1,200 帧，SDR BT.709，48 kHz 双声道。逐帧检查时间戳，第 1 帧从零开始，每帧占 1,000 个 1/24,000 秒的时间单位。全部 1,200 个母版视频包按剪辑顺序与八段 ProRes 的 SHA-256 一一对应。对照 4K 底片逐一核验 16 位 RGB 图像头。

| 影片 | 画面 | 声音 | 大小 | 响度 LUFS | 真峰值 dBTP | 平均码值偏差 |
| --- | --- | --- | ---: | ---: | ---: | ---: |
"""+'\n'.join(rows)+"""

码值偏差用于定位错版和跳帧。将解码图像缩到 320 × 180，按 0–255 计算 RGB 平均绝对差。母版比对同一调色的 1080p 试片源序列，两份放映文件分别比对母版。最后一列链接到详细结果。按相邻帧差值找到的七个切点与[剪辑表](../film/finish/print.json)吻合，入点为 F175、349、529、661、721、873、997。片末淡黑以外未检出整帧静止。

原始混音有 2,400,000 对采样。母版声音与转成 24 位精度的总混音核对，放映版允许 AAC 在末尾补齐编码块。对三份文件分别在开场、切入弗洛姆前、步行和片尾取四个时间窗，左右声道单独与原混音做互相关，峰值时差均为零个采样。

## 补拍确实进入母版

从母版取出 [18 张 4K 帧](../work/review/readback/stills-0001.json)与无损调色图全幅比较。另从各处补拍抽查帧中，选出变化像素最多的一张。只统计投影范围内新旧灰阶差超过 16 级的位置，新旧三维底片使用同一套调色。最后两列以 0–255 表示母版分别与旧图、新图的平均绝对差。它检验实际使用的版本，地貌和运动的判断另见审片记录。

| 部位 | 帧号 | 变化像素数 | 对旧图 | 对新图 |
| --- | ---: | ---: | ---: | ---: |
"""+'\n'.join(regions)+"""

复核程序由 [check-print.sh](../tools/check-print.sh) 调用 [readback.py](../tools/readback.py) 和 [printcheck.py](../tools/printcheck.py)。源代码、素材与校验方法见[复建说明](复建.md)。交付目录另有 [SHA256SUMS](../dist/SHA256SUMS)。
"""
Path('notes/验收.md').write_text(note)
