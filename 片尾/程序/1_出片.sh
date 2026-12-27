#!/bin/bash
# 片尾：逐帧合成 → 声音 → 成片（后面接 3 秒声明卡），再做一次闪光检查。4 核电脑大约 4 分钟。后面加“教程”两个字，会多出一个带标注的版本。
# 要先有：前四幕的成片（倒带要用），work/src/t2_teaser.mp4 和 t2_se.mp4（链接在上一层 README）。那句原声先跑一次 python3 分离人声.py，两句机器念白先跑一次 python3 念白.py
set -e; cd "$(dirname "$0")"; mkdir -p work/film work/ex; C="scale=out_color_matrix=bt709:out_range=tv,setsar=1"; X="-c:v libx264 -preset medium -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -c:a aac -b:a 256k"
[ -f work/ex/skull.png ] || ffmpeg -nostdin -y -v error -ss 36.2 -i work/src/t2_teaser.mp4 -frames:v 1 work/ex/skull.png
if [ ! -f work/film/1871.jpg ]; then ffmpeg -nostdin -y -v error -i ../../第一幕/第一幕_成片.mp4 -frames:v 384 -start_number 0 -q:v 1 work/film/%04d.jpg & ffmpeg -nostdin -y -v error -i ../../第二幕/第二幕_成片.mp4 -start_number 384 -q:v 1 work/film/%04d.jpg & ffmpeg -nostdin -y -v error -i ../../第三幕/第三幕_成片.mp4 -start_number 816 -q:v 1 work/film/%04d.jpg & ffmpeg -nostdin -y -v error -i ../../第四幕/第四幕_成片.mp4 -start_number 1248 -q:v 1 work/film/%04d.jpg & wait; fi
python3 audio7.py                                      # 声音在前：红点要跟着念白的音量亮
for i in 0 1 2 3; do CVT=1 python3 e.py work/c $(seq -s, $i 4 455) & done; wait
python3 card.py work/card.png
ffmpeg -nostdin -y -v error -framerate 24 -i work/c/%04d.jpg -loop 1 -framerate 24 -t 3 -i work/card.png -i work/成片声音.wav -filter_complex "[0:v]$C,format=yuv420p[a];[1:v]$C,format=yuv420p,fade=in:0:8,fade=out:64:8[b];[a][b]concat=n=2:v=1:a=0[v];[2:a]apad=whole_dur=22[s]" -map "[v]" -map "[s]" $X -crf 17 -maxrate 24M -bufsize 36M -t 22 work/片尾_成片.mp4
python3 ../../第四幕/程序/flash6.py work/c 456
if [ "$1" = 教程 ]; then for i in 0 1 2 3; do python3 note7.py work/c work/n $i/4 & done; wait; ffmpeg -nostdin -y -v error -framerate 24 -i work/n/%04d.jpg -i work/教程版声音.wav -vf $C $X -crf 22 -maxrate 7M -bufsize 10M -t 20 work/片尾_带标注教程版.mp4; fi
