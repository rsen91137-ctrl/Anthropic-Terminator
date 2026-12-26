#!/bin/bash
# 从官方预告片里取出第一幕用到的那几秒。先把 4 个文件放进 work/src/（下载地址见上一层 README“原片从哪来”），再运行一次。
set -e; cd "$(dirname "$0")"; mkdir -p work/src work/raw work/dvd work/hud work/seq
for f in t2_4k.mkv t2_teaser.mp4 t2_se.mp4 feat.webm; do [ -f work/src/$f ] || { echo "缺 work/src/$f"; exit 1; }; done
x(){ mkdir -p $4; ffmpeg -v error -y -ss $2 -t $3 -i work/src/$1 -an -fps_mode passthrough -qscale:v 1 -qmin 1 $4/%03d.jpg; }
x t2_4k.mkv 57.45 0.85 work/raw/fire2        # 火里走出来
x t2_teaser.mp4 33.9 3.1 work/raw/face       # T-800 转头、红眼
x t2_teaser.mp4 22.8 1.2 work/raw/torso      # 流水线火花
x t2_se.mp4 95.1 1.7 work/raw/hk             # 空中战机
ffmpeg -v error -y -ss 19.6 -t 2.8 -i work/src/feat.webm -an -q:v 2 work/hud/%03d.jpg    # 机器视角
# 2000 年 DVD 预告：直接按时间读网上那份，不用下整个文件；60 帧的外壳里有重复帧，去掉
U="https://archive.org/download/0602-4/0602%284%29.mp4"
for s in "8.7 2.0 a" "100.35 4.9 c"; do set -- $s
  [ -f work/dvd/$3.mp4 ] || ffmpeg -v error -y -ss $1 -i "$U" -t $2 -an -c:v libx264 -crf 10 -preset veryfast work/dvd/$3.mp4
  mkdir -p work/dvd/$3; ffmpeg -v error -y -i work/dvd/$3.mp4 -vf "mpdecimate=hi=64*24:lo=64*8:frac=0.33" -fps_mode vfr -frame_pts 1 -q:v 2 work/dvd/$3/%04d.jpg; done
# 生成的视频拆成帧
v(){ mkdir -p work/seq/$2; ffmpeg -v error -y -i "../画面/视频/$1.mp4" -fps_mode passthrough -vf "scale=1920:1080:flags=lanczos,unsharp=5:5:0.6:5:5:0" -q:v 2 work/seq/$2/%03d.jpg; }
v 旧金山_2029 sf; v 机房_2029 hall; v 走上台 stage; echo 取帧完成
