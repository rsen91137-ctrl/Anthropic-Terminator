#!/bin/bash
# 取出第三幕用到的那几秒。先把 5 个预告片放进 work/src/（下载地址见上一层 README“素材在哪”），再运行一次。
# 听证会和 1951 年影片是公共领域，脚本自己下载要用的那一小段。
set -e; cd "$(dirname "$0")"; mkdir -p work/src work/ex; S=work/src
for f in t1_35.mp4 t2_4k.mkv t2_teaser.mp4 t2_se.mp4 t3.mp4; do [ -f $S/$f ] || { echo "缺 $S/$f"; exit 1; }; done
H=https://www-senate-gov-media-srs.akamaized.net/hls/live/2036788/judiciary/judiciary072523/master/index_1_00
for k in 200 201 202 203 204; do [ -s $S/hearing_$k.ts ] || curl -sfL --retry 3 -o $S/hearing_$k.ts $H$k.ts; done; cat $S/hearing_20[0-3].ts > $S/oath.ts      # 每段 12 秒，200 从 39:48 开始
[ -s $S/switch.mpg ] || curl -sfL --retry 3 -r 1338067538-1354067538 -o $S/switch.mpg https://archive.org/download/gov.doe.0800009/gov.doe.0800009.mpeg                 # 18:43 前后，16 MB
t(){ mkdir -p work/ex/$1; ffmpeg -nostdin -y -v error -ss $3 -i $S/$2 -an -vf "${5}fps=24" -frames:v $4 -start_number 0 -q:v 1 work/ex/$1/%03d.jpg; }      # 名字 文件 起点（秒） 帧数
t oath oath.ts 26.6 72 & t dario hearing_204.ts 11.25 18 & t swear t2_4k.mkv 93.70 40 & t laser t1_35.mp4 71.30 20 & wait
t fire t1_35.mp4 54.60 34 & t walk t1_35.mp4 58.40 66 & t morph t1_35.mp4 80.00 64 & t t3 t3.mp4 125.60 36 & wait
t asm1 t2_teaser.mp4 13.10 36 & t asm2 t2_teaser.mp4 16.90 72 & t asm3 t2_teaser.mp4 20.00 42 & t asm4 t2_teaser.mp4 23.90 50 & wait
t asm5 t2_teaser.mp4 26.00 70 & t asm6 t2_teaser.mp4 29.10 78 & t asm7 t2_teaser.mp4 32.30 100 & t skull t2_teaser.mp4 36.08 21 & wait
t t1000 t2_se.mp4 45.80 24 & t t1000_big t2_se.mp4 45.80 24 "crop=1600:1080:160:0,scale=1920:1296:flags=lanczos," & t smoke t2_4k.mkv 85.70 74 & wait      # t1000_big 想更清楚就再跑 放大.py
mkdir -p work/ex/switch work/sw; ffmpeg -nostdin -y -v error -i $S/switch.mpg -vf "fieldmatch=order=auto:combmatch=full,yadif=deint=interlaced,decimate,crop=700:466:10:6,scale=1400:-2" -fps_mode passthrough -frames:v 130 -q:v 1 work/sw/%04d.jpg
for k in $(seq 87 129); do cp work/sw/$(printf %04d $k).jpg work/ex/switch/$(printf %03d $((k-87))).jpg; done; echo 取帧完成
