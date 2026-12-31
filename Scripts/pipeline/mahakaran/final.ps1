$r = 'D:/PWWork/results/mahakaran/step3_building'
New-Item -ItemType Directory -Force $r | Out-Null
Remove-Item D:\PWWork\mahakaran\final.done, D:\PWWork\mahakaran\chain.done -ErrorAction SilentlyContinue
& D:\PWWork\mahakaran\chain.ps1 -Steps 'meshes,level' -Extra "PW_SHOTS=$r"
& D:\TOOLS\venvs\geo\Scripts\python.exe D:\PWWork\mahakaran\shrink.py $r
& D:\TOOLS\venvs\geo\Scripts\python.exe D:\PWWork\mahakaran\match.py $r
"all" | Set-Content D:\PWWork\mahakaran\final.done
