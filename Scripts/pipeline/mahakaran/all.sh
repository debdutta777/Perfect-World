# all.sh: after a change of building, hall or tank: collision plan and set, then secretariat and tank, one after another
M=/d/PWWork/mahakaran; F=D:/PWWork/artlab/fbx/mahakaran; rm -f $M/all.end; cd /d/PWWork/worktrees/w-renew/Tools/Art/blender
B="/d/TOOLS/blender/blender.exe -b --factory-startup --python build_mahakaran.py --"
($B --solid && /d/TOOLS/venvs/geo/Scripts/python.exe -B kit_mahakaran_solid.py plan $F/solid_raw.npz $F/solid_plan.json && bash $M/one.sh ${1:-solid,secretariat,tank}) > $M/all.log 2>&1; echo END $? > $M/all.end
