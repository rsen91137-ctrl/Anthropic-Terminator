#!/bin/bash
# 逐帧合成 → 声音 → 成片（work/第三幕_成片.mp4），再做一次闪光检查。4 核电脑大约 5 分钟。后面加“教程”两个字，会多出一个带标注的版本。
set -e; cd "$(dirname "$0")"; mkdir -p work; X="-vf scale=out_color_matrix=bt709:out_range=tv,setsar=1 -c:v libx264 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -c:a aac -b:a 256k"
for i in 0 1 2 3; do CVT=1 python3 b4.py work/c $(seq -s, $i 4 431) & done; wait
python3 audio4.py
ffmpeg -nostdin -y -v error -framerate 24 -i work/c/%04d.jpg -i work/成片声音.wav $X -crf 17 -t 18 work/第三幕_成片.mp4
python3 flash4.py work/c 0 432
if [ "$1" = 教程 ]; then for i in 0 1 2 3; do python3 note4.py work/c work/n $i/4 & done; wait; ffmpeg -nostdin -y -v error -framerate 24 -i work/n/%04d.jpg -i work/教程版声音.wav $X -crf 21 -t 19 work/第三幕_带标注教程版.mp4; fi
