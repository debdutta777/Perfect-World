# lv.sh <shots folder> <cameras> [extra]: builds the level and takes pictures, waits, prints the result
cd /d/PWWork/worktrees/w-school
powershell -ExecutionPolicy Bypass -File Scripts/pipeline/schools/campus/steps.ps1 level -Extra "PW_SHOTS=D:/PWWork/results/schools/lalkuthi/$1;PW_CAMERAS=$2;$3" 2>&1 | grep -i "error" | head -5
git restore Config/DefaultEngine.ini; cat /d/PWWork/schools/campus/ue_level.done; grep PWART /d/PWWork/schools/campus/ue_level.log | cut -c1-1800 | tail -40
