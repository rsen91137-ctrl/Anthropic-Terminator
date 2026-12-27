#!/bin/bash
# 改版新用到的原片帧，每秒 24 帧。第一个参数：放预告片的文件夹（文件名和 ../../程序/1_取帧.sh 里一样）
S=${1:-film}; mkdir -p car dot chip
ffmpeg -nostdin -v error -y -ss 48.33 -i "$S/t1_35.mp4" -t 2.05 -vf fps=24 -q:v 1 car/%03d.jpg    # 1984 预告：警局玻璃大门，第 19 帧撞上，28 帧起碎片满屏
ffmpeg -nostdin -v error -y -ss 71.60 -i "$S/t1_35.mp4" -t 1.70 -vf fps=24 -q:v 1 dot/%03d.jpg    # 1984 预告：红点落在额头上，第 16 帧起停稳
ffmpeg -nostdin -v error -y -ss 80.70 -i "$S/t2_se.mp4" -t 10.1 -vf fps=24 -q:v 1 chip/%03d.jpg   # T2 特别版预告：第 217 帧 PORT OPEN，223 花屏，229 缩成一条，235 缩成一个点
