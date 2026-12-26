#!/bin/bash
# 用 Blender 渲那扇钢门，只用处理器，4 核大约 15 分钟。先 pip install bpy numpy opencv-python-headless pillow
set -e; cd "$(dirname "$0")/门"; mkdir -p out
python3 tex.py; python3 textpic.py '从下一代 Opus 模型开始' '我们将拦截预训练研究'      # 拉丝贴图；门上那句话，改字就改这里
python3 door.py hall 1.0 18 feedA:900 feedB:900:push=7.5 htext:0:only=text
python3 door.py close 1.0 20 shut0:0:band=-1.8 shut1:0 shut2:0:band=1.8 ctext:0:only=text cred:0:only=red
python3 door.py close .75 16 $(python3 jobs.py close)
python3 door.py hall .6 14 $(python3 jobs.py hall); echo 门渲完了
