#!/bin/bash
# 从六条预告片里取第四幕要用的帧。先把片子放进 work/src/：t3.mp4 t2_4k.mkv t2_se.mp4 t2_teaser.mp4 t1_35.mp4（链接在上一层 README）
set -e; cd "$(dirname "$0")"; for f in t3.mp4 t2_4k.mkv t2_se.mp4 t2_teaser.mp4 t1_35.mp4; do [ -f work/src/$f ] || { echo "缺 work/src/$f"; exit 1; }; done
t(){ mkdir -p work/ex/$1; ffmpeg -nostdin -y -v error -ss $3 -i work/src/$2 -an -vf "fps=${5:-24}" -frames:v $4 -start_number 0 -q:v 1 work/ex/$1/%03d.jpg; }
t mon t3.mp4 41.55 10 & t gen t3.mp4 42.06 11 & t map t3.mp4 42.46 13 & t room t3.mp4 43.50 14 & wait
t ops t3.mp4 44.20 20 & t traj t3.mp4 46.44 11 & t city t3.mp4 35.22 26 & t mush t3.mp4 36.38 36 & wait
t hk t3.mp4 37.90 47 & t swarm t3.mp4 94.05 40 & t army t3.mp4 97.48 12 & t fire t3.mp4 21.50 72 & wait
t emerge t3.mp4 124.30 74 & t truck t3.mp4 115.80 26 & t pov1 t3.mp4 56.80 17 & t pov2 t3.mp4 106.10 14 & wait
t hk2 t2_se.mp4 95.0 58 30 & t eye t2_teaser.mp4 34.80 18 & t bldg t2_4k.mkv 83.30 60 & t fog t1_35.mp4 14.25 36 & wait; echo 取帧完成
