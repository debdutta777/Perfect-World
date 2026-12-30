#!/bin/sh
# b.sh <log tag> <args>
t=$1; shift; cd /d/PWWork/worktrees/w-renew/Tools/Art/blender
/d/TOOLS/blender/blender.exe -b -t 4 --factory-startup --python build_mahakaran.py -- "$@" > /d/PWWork/mahakaran/$t.log 2>&1
grep -E "PART|CHECK|STAGE|MAHAKARAN|Error|line [0-9]+|queue" /d/PWWork/mahakaran/$t.log | cut -c1-2500
