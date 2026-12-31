# exp.sh part,part : export to a side folder, then take over what changed
M=/d/PWWork/mahakaran; rm -f $M/s8/exp.done
for p in ${1//,/ }; do bash $M/s5/exp.sh $p; cp $M/s5/exp.log $M/s8/exp_$p.log; /d/TOOLS/venvs/geo/Scripts/python.exe $M/newer.py $M/s5/t /d/PWWork/artlab/fbx/mahakaran; done > $M/s8/exp.out 2>&1
echo done > $M/s8/exp.done
