#!/bin/bash
# 取出第二幕用到的那几秒。先把 3 个预告片和 1947 年纪录片放进 work/src/（下载地址见上一层 README“素材在哪”），再运行一次。
set -e; cd "$(dirname "$0")"; mkdir -p work/src work/ex
for f in t2_4k.mkv t2_teaser.mp4 t2_se.mp4 MakingBo1947.mp4; do [ -f work/src/$f ] || { echo "缺 work/src/$f"; exit 1; }; done
x(){ mkdir -p work/ex/$1; ffmpeg -nostdin -v error -y -ss $3 -t $4 -i work/src/$2 -an -vf "$5" -fps_mode passthrough -q:v 1 -qmin 1 work/ex/$1/%03d.jpg; }
A="crop=1420:1080:250:0"; B="crop=1440:1080:240:0"; K="scale=2640:2160"
x mold t2_teaser.mp4 50.90 2.0 "$A" & x face t2_teaser.mp4 74.15 2.1 "$A" & x wheel t2_teaser.mp4 58.40 0.6 "$A" & x term t2_teaser.mp4 56.36 1.6 "$A" & wait
x port t2_se.mp4 89.65 1.2 "$B" & x fence t2_se.mp4 132.78 0.86 "$B" & x pistol t2_4k.mkv 82.74 0.56 "$K" & x mini t2_4k.mkv 38.03 0.56 "$K" & wait
x scan t2_teaser.mp4 43.80 1.4 null & x book MakingBo1947.mp4 542.70 2.0 null & wait; echo 取帧完成
