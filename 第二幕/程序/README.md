# 程序

重新渲染第二幕用的代码。用剪辑软件自己剪就不用看这里。

需要：Python 3（numpy、scipy、opencv-python-headless、pillow、bpy）、ffmpeg。改仓库页的样子才要 Node 和 playwright。

1. 把 3 个预告片和 1947 年纪录片下载到 `work/src/`，链接在上一层 [README](../README.md) 的“素材在哪”：`t2_4k.mkv`、`t2_teaser.mp4`、`t2_se.mp4`、`MakingBo1947.mp4`。
2. 运行 `./1_取帧.sh`。
3. 运行 `./2_渲门.sh`，用 Blender 渲那扇钢门，大约 15 分钟。
4. 运行 `./3_出片.sh`，得到 `work/第二幕_成片.mp4`，最后会自动做闪光检查。

| 文件 | 管什么 |
| --- | --- |
| `b3.py` | 主程序：每一帧放什么。`pic3(t)` 里 t 是幕内第几帧，0 就是 0:16:00；门上的字怎么闪看 `lamp(t)` |
| `b2.py` | 公用部分：取原片、镜头砸进来、GitHub 墙、打碎、年份数字 |
| `crt.py` | 门里那句绿字，按原片屏幕的光点画 |
| `shots3.py` | 镜头清单，教程版的标注从这里来 |
| `audio3.py` | 鼓和音效，全部现场合成；后面加 `sfx` 只出音效 |
| `flash3.py` | 闪光检查 |
| `note3.py` | 出教程版：先跑完第 4 步，再运行 `python3 note3.py 0` 到 `3` |
| `layers.py` | 单独导出自制镜头和图层 |
| `pages.html`、`pages.js` | 仓库页、下架页、最后一格的网页 |
| `门/` | 钢门模型、灯光、调色；改门上的字就改 `2_渲门.sh` 里那两句 |

`fonts/` 里的 Inter、Anton、Fusion Pixel 都是 SIL Open Font License 1.1。
