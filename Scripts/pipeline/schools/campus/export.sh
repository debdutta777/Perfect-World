cd /d/PWWork/schools/campus; rm -f export.done
/d/TOOLS/blender/blender.exe -b --factory-startup --python-exit-code 1 -P D:/PWWork/worktrees/w-school/Tools/Art/blender/kit_campus_lalkuthi.py -- "$@" > export.log 2>&1
echo "exit $?" > export.done
