#!/bin/bash
# 逐帧合成 → 声音 → 成片（work/第二幕_成片.mp4），再做一次闪光检查。4 核电脑大约 3 分钟。
set -e; cd "$(dirname "$0")"; mkdir -p work
for i in 0 1 2 3; do python3 b3.py c $(seq -s, $i 4 431) full & done; wait
python3 audio3.py; python3 audio3.py sfx
ffmpeg -nostdin -y -v error -framerate 24 -start_number 24 -i work/c/%04d.jpg -i work/鼓加音效.wav -vf "scale=out_color_matrix=bt709:out_range=tv,setsar=1" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -c:a aac -b:a 256k -t 18 work/第二幕_成片.mp4
python3 flash3.py work/c 432 24
