# collision plan, collision set, and the shapes for walks and traffic
M=/d/PWWork/mahakaran; F=D:/PWWork/artlab/fbx/mahakaran; rm -f $M/s8/solid.done; until [ -f $M/s8/exp.done ]; do sleep 2; done
cd /d/PWWork/worktrees/w-renew/Tools/Art/blender; B="/d/TOOLS/blender/blender.exe -b --factory-startup --python"
($B build_mahakaran.py -- --solid && /d/TOOLS/venvs/geo/Scripts/python.exe -B kit_mahakaran_solid.py plan $F/solid_raw.npz $F/solid_plan.json && $B build_mahakaran.py -- --only solid && $B $M/s5/clear.py -- $M/route_tour.txt $M/route_round.txt) > $M/s8/solid.log 2>&1; echo "END $?" > $M/s8/solid.done
