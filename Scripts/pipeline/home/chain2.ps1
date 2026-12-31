# Build, look, then tests:  chain2.ps1 -N 3 [-Tests "..."] [-NoBuild] [-After chain1]
param([string]$N, [string]$Tests = '', [switch]$NoBuild, [switch]$NoLook, [string]$After = '')
$m='D:\PWWork\home'; Remove-Item "$m\chain2.done" -ErrorAction SilentlyContinue
if ($After) { while (-not (Test-Path "$m\$After.done")) { Start-Sleep 1 } }
if (-not $NoBuild) { & "$m\build.ps1" -Log "b$N"; if ((Get-Content "$m\b$N.done") -ne 'exit 0') { 'build failed' | Set-Content "$m\chain2.done"; exit 1 } }
if (-not $NoLook) { & "$m\look.ps1" -Log "look$N" -Step "s$N" }
if ($Tests) { & "$m\tests.ps1" -Log "t$N" -Filters $Tests }
'done' | Set-Content "$m\chain2.done"
