# blender build_mahakaran.py in the background: bl.sh <log name> args...
cd /d/PWWork/worktrees/w-renew/Tools/Art/blender; L=/d/PWWork/mahakaran/bl_$1.log; shift; rm -f $L.end
(/d/TOOLS/blender/blender.exe -b --factory-startup --python build_mahakaran.py -- "$@" > $L 2>&1; echo END > $L.end) &
for i in $(seq 1 27); do sleep 2; [ -f $L.end ] && break; done; grep -v "^Fra\|^$\|Saved\|Deprec\|use_nodes" $L | tail -${N:-14} | cut -c1-900; [ -f $L.end ] && echo FINISHED
