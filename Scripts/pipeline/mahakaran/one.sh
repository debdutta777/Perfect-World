# one.sh <part>: exports one part to a side folder and copies only new or really changed models (an FBX carries its export time)
cd /d/PWWork/worktrees/w-renew/Tools/Art/blender; M=/d/PWWork/mahakaran; T=$M/fbxtmp; F=/d/PWWork/artlab/fbx/mahakaran; rm -f $M/one.end; rm -rf $T; mkdir -p $T
cp $F/solid_plan.json $T/ 2>/dev/null
/d/TOOLS/blender/blender.exe -b --factory-startup --python build_mahakaran.py -- --only ${1:-secretariat} --out D:/PWWork/mahakaran/fbxtmp > $M/one.log 2>&1
rm -f $T/solid_plan.json; /d/TOOLS/venvs/geo/Scripts/python.exe $M/newer.py $T $F >> $M/one.log 2>&1; echo END $? > $M/one.end
