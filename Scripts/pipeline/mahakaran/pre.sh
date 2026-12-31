cd /d/PWWork/mahakaran; (PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 timeout 1500 /d/TOOLS/blender/blender.exe -b --factory-startup --python-use-system-env --python-exit-code 3 --python preview.py -- $1 $2 $3 > pre.log 2>&1; echo END >> pre.log) &
for i in $(seq 1 26); do sleep 2; tail -1 pre.log | grep -q END && break; done
grep -v "^Fra\|^$\|Saved" pre.log | tail -${4:-20} | cut -c1-900
