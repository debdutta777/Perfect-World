# bl.sh <log> <blender args after -->: one Blender run of build_kit.py in w-home
L=/d/PWWork/home/$1.log; shift; rm -f $L.end
while tasklist | grep -qi '^blender.exe'; do sleep 1; done
cd /d/PWWork/worktrees/w-home/Tools/Art/blender
/d/TOOLS/blender/blender.exe -b -t 8 --factory-startup --python build_kit.py -- "$@" > $L 2>&1; echo "END $?" > $L.end
