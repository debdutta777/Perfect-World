param([string]$Steps = 'fx,surfaces,level', [string]$Walk = '', [string]$Exec = '', [string]$Build = '0', [int]$Fps = 60)
$m = 'D:\PWWork\mahakaran'; Remove-Item "$m\s8\chain.done" -ErrorAction SilentlyContinue
if ($Build -eq '1') { & "$m\build.ps1"; if ((Get-Content "$m\build.done") -ne 'exit 0') { 'build failed' | Set-Content "$m\s8\chain.done"; exit 1 } }
foreach ($s in $Steps.Split(',')) {
  if (-not $s) { continue }
  foreach ($try in 1..3) {
    & "$m\ue.ps1" -What $s -Extra "PW_FAMILY=mahakaran,vehicle,transitglass;PW_FX_STAGE=particles;PW_HDRI=D:/PWWork/artlab/renew/hdri;PW_SHOTS=D:/PWWork/results/mahakaran/step8_fixes/editor;PW_CAMERAS=none"
    if ($s -eq 'fx' -or (Test-Path "$m\ue_$s.json")) { break }
    Start-Sleep 10
  }
  if ($s -ne 'fx' -and -not (Test-Path "$m\ue_$s.json")) { "stopped at $s" | Set-Content "$m\s8\chain.done"; exit 1 }
}
foreach ($p in $Walk.Split(',')) { if ($p) { & "$m\walk.ps1" -Part $p -Out 'D:\PWWork\results\mahakaran\step8_fixes' -Exec $Exec -Fps $Fps } }
"done $Steps $Walk" | Set-Content "$m\s8\chain.done"
