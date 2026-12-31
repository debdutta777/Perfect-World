# next.ps1 [-NoBuild] [-Steps level] [-Cameras i] [-Parts tour,...]: build, bake, then the scripted walks
param([switch]$NoBuild, [string]$Steps = 'level', [string]$Cameras = 'i2', [string]$Parts = 'tour')
$m = 'D:\PWWork\mahakaran'; Remove-Item "$m\next.done" -ErrorAction SilentlyContinue
if (-not $NoBuild) { & "$m\build.ps1"; if ((Get-Content "$m\build.done") -ne 'exit 0') { 'build failed' | Set-Content "$m\next.done"; exit 1 } }
if ($Steps) {
  & "$m\bake.ps1" -NoBuild -Steps $Steps -Extra "PW_SHOTS=D:/PWWork/results/mahakaran/step4_play/editor;PW_CAMERAS=$Cameras"
  if ((Get-Content "$m\chain.done") -notmatch 'chain done') { 'bake failed' | Set-Content "$m\next.done"; exit 1 }
}
foreach ($p in $Parts.Split(',')) { if ($p) { & "$m\walk.ps1" -Part $p } }
'done' | Set-Content "$m\next.done"
