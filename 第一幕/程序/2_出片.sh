#!/bin/bash
# 底片 → 特效和文字 → 声音 → 成片（work/第一幕_成片.mp4）。4 核电脑大约 3 分钟。
set -e; cd "$(dirname "$0")"; mkdir -p work
python3 plates.py 0-383 & python3 title.py 96-119 & python3 title.py 120-143 & wait     # title.py：黑场那三排字
for r in 0-95 96-191 192-287 288-383; do node render.js $r work/o & done; wait
node fx.js stills & python3 audio.py & wait
E="-c:v libx264 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart"
C="scale=out_color_matrix=bt709:out_range=tv,setsar=1"
ffmpeg -y -v error -framerate 24 -i work/o/%04d.jpg -loop 1 -framerate 24 -t 4 -i work/st/card.png -i work/aud/mix.wav -filter_complex "[0:v]$C,format=yuv420p[a];[1:v]$C,format=yuv420p,fade=in:0:8,fade=out:88:8[b];[a][b]concat=n=2:v=1:a=0[v];[2:a]apad=whole_dur=20[s]" -map "[v]" -map "[s]" $E -crf 19 -g 24 -c:a aac -b:a 256k -t 20 work/第一幕_成片.mp4
python3 verify.py
