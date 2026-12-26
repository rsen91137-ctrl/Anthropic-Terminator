#!/bin/bash
# 用 Blender 渲钢板、灯和碎玻璃，只用处理器，4 核大约 50 分钟。先 pip install bpy numpy opencv-python-headless pillow scipy
# 中途断了再跑一次就行，已经渲好的会跳过。
cd "$(dirname "$0")/钢板"; mkdir -p out; [ -f steel.png ] || python3 ../../../第二幕/程序/门/tex.py       # 拉丝贴图，和第二幕的门同一张。改字：改 glyphs.py 和 state.py 里的那几个字，再运行 python3 glyphs.py
M="$(seq -s, 136 143)"; K="48,56,64,72,80,88,95,108,119,120,127,128,135,$M,144,152,160,167"
left(){ local r=""; for k in ${2//,/ }; do [ -f out/$1$(printf %03d $k).npy ] || r="$r,$k"; done; echo "${r#,}"; }
go(){ local r=$(left $1 $2); [ -z "$r" ] || THREADS=2 python3 plate.py $3 $4 $1:$r; }                                # S 钢，L 字和灯，G 碎玻璃
(go S $K,240,246,251 .8 20; go G 122,124,126,130,132,134 .7 20) > out/1.log 2>&1 & (go L $K,246 .8 16; go G 121,123,125,127,129,131,133,135 .7 20) > out/2.log 2>&1 & wait
echo "还缺：$(left S $K,240,246,251) $(left L $K,246) $(left G $(seq -s, 121 127),$(seq -s, 129 135))"
