#!/bin/bash
# 新版用到的原片帧。第一个参数：放预告片的文件夹（文件名和 ../../程序/1_取帧.sh 里一样）。其余几段照旧用 1_取帧.sh 取
S=${1:-film}; mkdir -p ex/door ex/brow ex/axe_raw ex/axe army
ffmpeg -nostdin -v error -y -ss 48.33 -i "$S/t1_35.mp4" -t 2.05 -vf fps=24 -start_number 0 -q:v 1 ex/door/%03d.jpg     # 1984 预告：警局玻璃大门，第 18 帧撞上
ffmpeg -nostdin -v error -y -ss 72.10 -i "$S/t1_35.mp4" -t 1.20 -vf fps=24 -start_number 0 -q:v 1 ex/brow/%03d.jpg     # 1984 预告：红点停在额头上
ffmpeg -nostdin -v error -y -ss 134.0 -i "$S/t2_se.mp4" -t 1.75 -q:v 1 ex/axe_raw/%03d.jpg                             # T2 特别版预告，每秒 30 帧：抡斧子，砸处理器
n=0; for k in 7 8 9 11 12 13 16 17 19 20; do cp ex/axe_raw/$(printf %03d $k).jpg ex/axe/$(printf %03d $n).jpg; n=$((n+1)); done
ffmpeg -nostdin -v error -y -i ../../../第一幕/画面/视频/机房_2029.mp4 army/%03d.png                                      # 走廊两边站满机器的那条视频
