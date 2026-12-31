# All model exports after a change of the building: collision plan, collision set, building. models.sh [parts]
cd /d/PWWork/worktrees/w-renew/Tools/Art/blender; F=D:/PWWork/artlab/fbx/mahakaran; L=/d/PWWork/mahakaran/models.log; rm -f $L.end; B="/d/TOOLS/blender/blender.exe -b --factory-startup --python build_mahakaran.py --"
($B --solid && /d/TOOLS/venvs/geo/Scripts/python.exe -B kit_mahakaran_solid.py plan $F/solid_raw.npz $F/solid_plan.json && $B --only solid,${1:-secretariat}) > $L 2>&1; echo END $? > $L.end
