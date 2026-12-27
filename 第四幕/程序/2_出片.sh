#!/bin/bash
# 逐帧合成 → 音效 → 成片（work/第四幕_成片.mp4），再做一次闪光检查。4 核电脑大约 10 分钟。后面加“教程”两个字，会多出一个带标注的版本。
set -e; cd "$(dirname "$0")"; [ -d work/cap ] || node 截图.js; X="-vf scale=out_color_matrix=bt709:out_range=tv,setsar=1 -c:v libx264 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -c:a aac -b:a 256k"
for i in 0 1 2 3; do CVT=1 python3 a4.py work/c $(seq -s, $i 4 623) & done; wait
python3 audio6.py
ffmpeg -nostdin -y -v error -framerate 24 -i work/c/%04d.jpg -i work/只有音效.wav $X -crf 18 -maxrate 14M -bufsize 21M -t 26 work/第四幕_成片.mp4
python3 flash6.py work/c 624
if [ "$1" = 教程 ]; then for i in 0 1 2 3; do python3 note6.py work/c work/n $i/4 & done; wait; ffmpeg -nostdin -y -v error -framerate 24 -i work/n/%04d.jpg -i work/教程版声音.wav $X -crf 21 -t 27 work/第四幕_带标注教程版.mp4; fi
