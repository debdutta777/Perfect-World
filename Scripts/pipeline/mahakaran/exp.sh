# exp.sh parts : export into a side folder; exp.sh copy : take over what changed (only while no bake reads the folder)
cd /d/PWWork/worktrees/w-renew/Tools/Art/blender; T=/d/PWWork/mahakaran/s5/t; F=D:/PWWork/artlab/fbx/mahakaran
rm -rf $T; mkdir -p $T; cp $F/solid_plan.json $T/
/d/TOOLS/blender/blender.exe -b --factory-startup --python build_mahakaran.py -- --only $1 --out D:/PWWork/mahakaran/s5/t > /d/PWWork/mahakaran/s5/exp.log 2>&1
rm $T/solid_plan.json; grep -E "PART|OK|FAIL|Error" /d/PWWork/mahakaran/s5/exp.log | cut -c1-200
