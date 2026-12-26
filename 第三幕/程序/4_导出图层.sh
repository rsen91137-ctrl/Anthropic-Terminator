#!/bin/bash
# 单独导出自制镜头和图层，放进上一层的“自制镜头”和“图层”。先跑完第 1、2 步。4 核电脑大约 4 分钟。
set -e; cd "$(dirname "$0")"; export CVT=1; L=work/图层; V="-vf scale=out_color_matrix=bt709:out_range=tv,setsar=1 -c:v libx264 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart"
for i in 0 1 2; do python3 layers4.py clips $i/3 & done; wait
python3 layers4.py stills & python3 layers4.py glass & python3 layers4.py word & python3 layers4.py light & wait
mkdir -p ../自制镜头 ../图层; cp $L/*.png ../图层/
for d in $L/c/*/; do n=$(basename $d); ffmpeg -nostdin -y -v error -framerate 24 -i $d%03d.jpg $V -crf 14 ../自制镜头/$n.mp4; done
for d in $L/l/*/; do n=$(basename $d); ffmpeg -nostdin -y -v error -framerate 24 -i $d%03d.png $V -crf 12 ../图层/${n}_黑底.mp4; done
for d in $L/m/*/; do n=$(basename $d); ffmpeg -nostdin -y -v error -framerate 24 -i $d%03d.png -vf scale=out_color_matrix=bt709:out_range=tv -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -alpha_bits 16 -vendor apl0 -colorspace bt709 -color_primaries bt709 -color_trc bt709 ../图层/${n}_透明.mov; done
