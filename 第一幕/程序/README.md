# 程序

重新渲染第一幕用的代码。用剪辑软件自己剪就不用看这里。

需要：Python 3（numpy、scipy、opencv-python-headless）、Node（playwright 加 Chromium）、ffmpeg。

1. 把 4 个预告片下载到 `work/src/`，链接在上一层 [README](../README.md) 的“原片从哪来”：`t2_4k.mkv`（4K 扫描）、`t2_teaser.mp4`（先导预告）、`t2_se.mp4`（特别版预告）、`feat.webm`（2017 花絮）。DVD 预告由脚本直接按时间读，不用下。
2. 运行 `./1_取帧.sh`。
3. 可选：运行 `python3 sr.py`，用 [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0) 把 DVD 那几个镜头修清楚。要 PyTorch，权重 `realesr-general-x4v3.pth` 和 `realesr-general-wdn-x4v3.pth` 放 `work/weights/`。
4. 运行 `./2_出片.sh`，得到 `work/第一幕_成片.mp4`，最后会自动检查切点、闪烁和声画对齐。

| 文件 | 管什么 |
| --- | --- |
| `plates.py` | 每一帧的底片：对位、调色、慢放、走廊前冲、穿眼 |
| `timeline.js` | 时间表、文字、终端、锁定框；改剪辑节奏就改这里的 `state(f)` |
| `post.glsl.js` | 特效：冲击波、裂缝、扫描线、倒带、抖、色差 |
| `audio.py` | 鼓和音效，全部现场合成 |
| `render.js` | `node render.js 0-383 目录`，加 `note` 出教程版 |
| `fx.js` | 单独导出特效叠加层和图层 |
| `rep.py` | 调 Replicate，带花费上限。密钥只从环境变量 `REPLICATE_API_TOKEN` 读，不要写进文件 |

`fonts/` 里的 Michroma、IBM Plex Mono、思源黑体都是 SIL Open Font License 1.1。
