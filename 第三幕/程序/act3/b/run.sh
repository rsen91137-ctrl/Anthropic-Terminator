#!/bin/bash
# run.sh OUT "a-b c-d ..." PROCS : render ranges of frames
o=$1; p=$3; L=(); for r in $2; do for k in $(seq ${r%-*} ${r#*-}); do L+=($k); done; done
for i in $(seq 0 $((p-1))); do s=""; for ((j=i;j<${#L[@]};j+=p)); do s="$s,${L[j]}"; done; python3 b4.py $o ${s#,} & done; wait; echo DONE
