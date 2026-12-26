#!/bin/bash
# every film frame act three uses, at 24 a second: name source start count      (sources go to ../film/src, the hearing to sen/, the 1951 film to sw/)
cd "$(dirname "$0")"; S=../film/src; X=${1:-ex}; mkdir -p $X
t(){ mkdir -p $X/$1; ffmpeg -nostdin -y -v error -ss $3 -i $2 -vf "fps=24" -frames:v $4 -start_number 0 -q:v 1 $X/$1/%03d.jpg; echo $1 $(ls $X/$1 | wc -l); }
t oath sen/oath.ts 26.6 72 & t dario sen/ts/00204.ts 11.25 18 & t swear $S/t2_4k.mkv 93.70 40 & t laser $S/t1_35.mp4 71.30 20 & wait          # hearing 40:14.60 and 40:47.25
t fire $S/t1_35.mp4 54.60 34 & t walk $S/t1_35.mp4 58.40 66 & t morph $S/t1_35.mp4 80.00 64 & t t3 ../film/t3/t3.mp4 125.60 36 & wait
t asm1 $S/t2_teaser.mp4 13.10 36 & t asm2 $S/t2_teaser.mp4 16.90 72 & t asm3 $S/t2_teaser.mp4 20.00 42 & t asm4 $S/t2_teaser.mp4 23.90 50 & wait
t asm5 $S/t2_teaser.mp4 26.00 70 & t asm6 $S/t2_teaser.mp4 29.10 78 & t asm7 $S/t2_teaser.mp4 32.30 100 & t skull $S/t2_teaser.mp4 36.08 21 & wait
t t1000 $S/t2_se.mp4 45.80 24 & t smoke $S/t2_4k.mkv 85.70 74 & wait                                                                          # t1000 is then enlarged with sr4.py
# the switch: a 16 MB piece of gov.doe.0800009.mpeg around 18:43, saved as sw/g.mpg
if [ -f sw/g.mpg ] && [ ! -f sw/f_0087.jpg ]; then ffmpeg -nostdin -y -v error -i sw/g.mpg -vf "fieldmatch=order=auto:combmatch=full,yadif=deint=interlaced,decimate,crop=700:466:10:6,scale=1400:-2" -fps_mode passthrough -q:v 1 sw/f_%04d.jpg; fi
mkdir -p $X/switch; for k in $(seq 87 129); do cp sw/f_$(printf %04d $k).jpg $X/switch/$(printf %03d $((k-87))).jpg; done; echo switch $(ls $X/switch | wc -l)
