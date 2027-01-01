# wk.sh <part> [more parts]: scripted game walks, one after another, result lines
cd /d/PWWork/worktrees/w-school
for p in "$@"; do powershell -ExecutionPolicy Bypass -File Scripts/pipeline/schools/campus/walk.ps1 -Part $p 2>&1 | grep -i error | head -3; git restore Config/DefaultEngine.ini
echo "== $p: $(cat /d/PWWork/schools/campus/walk_$p.done)"; ls /d/PWWork/results/schools/lalkuthi/walk/$p | tr '\n' ' '; echo; grep -E "PLACEWALK|PWWALK|WALK " /d/PWWork/schools/campus/walk_$p.log | grep -iE "stuck|fell|fall|summary|result|fps|problem|frame|end" | cut -c1-400| tail -12; done
