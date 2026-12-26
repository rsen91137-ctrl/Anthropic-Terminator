#!/bin/bash
# frames + sound -> the two videos:  ./pack.sh output-folder
cd "$(dirname "$0")"; O=$1; mkdir -p "$O"; V="scale=out_color_matrix=bt709:out_range=tv,setsar=1"; C="-pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart"
ffmpeg -nostdin -y -v error -framerate 24 -i ../fr/%04d.jpg -i act3.wav -vf "$V" -c:v libx264 -preset medium -crf 17 $C -t 18 "$O/第三幕_粗分镜.mp4" &
ffmpeg -nostdin -y -v error -framerate 24 -i ../nt/%04d.jpg -i guide4.wav -vf "$V" -c:v libx264 -preset medium -crf 21 $C -t 19 "$O/第三幕_粗分镜_带时间码.mp4" &
wait
for f in 第三幕_粗分镜 第三幕_粗分镜_带时间码; do echo "$f $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets,width,height,color_space -of csv=p=0 "$O/$f.mp4") $(ffmpeg -nostdin -v error -i "$O/$f.mp4" -f null - 2>&1 | wc -l) errors $(du -h "$O/$f.mp4" | cut -f1)"; done
