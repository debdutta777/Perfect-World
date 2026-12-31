# Bake changed surfaces and meshes, then build + look: chain3.ps1 -N 5 -Family homeroom
param([string]$N, [string]$Family = 'homeroom', [string]$Tests = '')
$m='D:\PWWork\home'; Remove-Item "$m\chain3.done","$m\chain2.done" -ErrorAction SilentlyContinue
& "$m\build.ps1" -Log "b$N"; if ((Get-Content "$m\b$N.done") -ne 'exit 0') { 'build failed' | Set-Content "$m\chain2.done"; exit 1 }
& "$m\ue.ps1" -What "surfaces$N" -Family $Family
& "$m\ue.ps1" -What "meshes$N" -Family $Family
& "$m\chain2.ps1" -N $N -NoBuild -Tests $Tests
