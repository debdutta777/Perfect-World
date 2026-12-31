# step 8: build, people, surfaces, meshes, level, then the walks
param([int]$Build=1, [int]$People=1, [string]$Steps='surfaces,meshes,level', [string]$Walk='looks,third,tour,round,tank,jumps,pushes,locked,pairs,speed')
$m='D:\PWWork\mahakaran'; Remove-Item "$m\s8\master.done" -ErrorAction SilentlyContinue
if ($Build) { & "$m\build.ps1"; if ((Get-Content "$m\build.done") -ne 'exit 0') { 'build failed' | Set-Content "$m\s8\master.done"; exit 1 } }
if ($People) { & "$m\s8\py.ps1" -Script D:/PWWork/worktrees/w-renew/Tools/Art/unreal/bake_people.py -Name bake_people -Extra 'PW_ART=D:/PWWork/worktrees/w-renew/Tools/Art' }
& "$m\s8\chain.ps1" -Steps "$Steps" -Walk "$Walk"
"done" | Set-Content "$m\s8\master.done"
