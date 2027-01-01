# One campus by its key: school.sh export <key> [--only a,b] | bake <key> | level <key> <folder> [cameras] [extra] | walk <key> <part...> | all <key> <folder>
# Logs and done files: D:\PWWork\schools\campus\<key>_*. Blender, Unreal and the game each run alone.
w=/d/PWWork/worktrees/w-school; m=/d/PWWork/schools/campus; here=$w/Scripts/pipeline/schools/campus
what=$1; key=$2; shift 2
art=$w/Tools/Art/blender/kit_campus_schools.py; [ "$key" = rajhansa ] && art=$w/Tools/Art/blender/kit_campus_rajhansa.py
case $what in
export) rm -f $m/${key}_export.done; mkdir -p /d/PWWork/artlab/fbx/campus_$key
  PW_SCHOOL=$key /d/TOOLS/blender/blender.exe -b --factory-startup --python-exit-code 1 -P $(cygpath -m $art) -- "$@" > $m/${key}_export.log 2>&1
  echo "exit $?" > $m/${key}_export.done; grep -E "SITE|Error|error|line [0-9]+|lamps" $m/${key}_export.log | tail -14; cat $m/${key}_export.done;;
surfaces) powershell -ExecutionPolicy Bypass -File $here/step.ps1 -What surfaces -Extra "PW_FAMILY=campus,campus_$key" > $m/${key}_surfaces.out 2>&1; cat $m/ue_surfaces.done; grep "PWART" $m/ue_surfaces.log | grep -iE "bad|fail|ok|problem|error" | tail -5;;
bake) powershell -ExecutionPolicy Bypass -File $here/step.ps1 -What meshes -Extra "PW_FAMILY=campus_$key" > $m/${key}_bake.out 2>&1; cat $m/ue_meshes.done; grep "PWART" $m/ue_meshes.log | grep -iE "bad|fail|ok|problem|error" | cut -c1-260 | tail -12;;
level) f=$1; c=$2; powershell -ExecutionPolicy Bypass -File $here/step.ps1 -What level -Extra "PW_SCHOOL=$key;PW_SHOTS=D:/PWWork/results/schools/$key/$f;PW_CAMERAS=$c;$3" > $m/${key}_level.out 2>&1
  cat $m/ue_level.done; grep "PWART" $m/ue_level.log | grep -vE "SHOT |picture" | cut -c1-700 | tail -12;;
walk) for p in "$@"; do powershell -ExecutionPolicy Bypass -File $here/walk.ps1 -School $key -Part $p 2>&1 | grep -i error | head -3; echo "== $key $p: $(cat $m/walk_${key}_$p.done)"; done;;
esac
