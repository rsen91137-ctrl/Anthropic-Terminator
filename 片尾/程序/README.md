# 程序

重新渲染片尾用的代码。用剪辑软件自己剪就不用看这里。

需要：Python 3（numpy、scipy、opencv-python-headless、pillow）、ffmpeg。整个仓库都要下载，倒带那一段用的是前四幕的成片。

1. 把 `t2_teaser.mp4`（先导预告）和 `t2_se.mp4`（特别版预告）放进 `work/src/`，链接在[第四幕](../../%E7%AC%AC%E5%9B%9B%E5%B9%95/README.md)的“素材在哪”。
2. `pip install demucs`，跑一次 `python3 分离人声.py`，去掉那句原声底下的配乐。不跑的话，成片里没有那句原声。
3. `pip install onnxruntime`，按 `念白.py` 开头写的网址下三个文件，跑一次 `python3 念白.py`，得到两句机器念白。
4. 运行 `./1_出片.sh`，得到 `work/片尾_成片.mp4`。后面加“教程”两个字，会多出一个带标注的版本。

| 文件 | 管什么 |
| --- | --- |
| `e.py` | 主程序。`FACTS` 是墙上的八条事实，`AT` 是每一条亮起来的帧，改字改时间都在这两行 |
| `audio7.py` | 音效、那句原声、两句念白 |
| `念白.py` | 两句机器念白，用免费的 Kokoro 语音模型，不模仿任何演员 |
| `shots7.py`、`note7.py` | 镜头清单、教程版 |
| `card.py` | 声明卡 |
