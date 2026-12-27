# 封面

左边 T-800，右边 Dario，两张画面拼成同一张脸，中间用 `ANTHROP\C` 里的那道 `\` 劈开。左边是起火冒烟的机房；右边是第一幕发布会那块白色大屏，橙色的 Claude 星芒完整露出来。画面 4:3，1600×1200。

封面图里有原片画面，所以图不放进仓库，这里只有程序。

```bash
python3 face.py 帧文件夹 birefnet_lite.onnx face.npz
```

```bash
python3 cover.py face.npz 头骨.png ../第一幕/画面/机房_2026.jpg 输出文件夹
```

- Dario：[参议院 2023-07-25 听证会官方录像](https://www.judiciary.senate.gov/committee-activity/hearings/oversight-of-ai-principles-for-regulation)，录像流第 369 段的第 270 帧，公有领域。抿嘴、嘴角上扬是他当时真实的表情。`face.py` 把前后 13 帧对齐，反推出一张更细的画面（这张画面按每一帧的位移、模糊和像素缩回去，要和当时拍到的一致），再顺着轮廓去掉录像的锯齿，之后只裁切、调色；细节全部来自录像本身，**没有用 AI 改脸**。
- 抠像：[BiRefNet lite](https://huggingface.co/onnx-community/BiRefNet_lite-ONNX)（MIT），只用来把人从背景里分出来。
- 头骨：[先导预告](https://archive.org/details/35mm-trailer-terminator-2-judgement-day-1991-teaser) 0:36.2 那一帧，左右翻转。
- 机房：第一幕的自制画面。星芒：第三幕用的同一个图标（simple-icons，CC0），大小和位置在 `cover.py` 里的 `STAR`。

出三张：`封面_白字.jpg`、`封面_红字.jpg`、`封面_无字.jpg`。
