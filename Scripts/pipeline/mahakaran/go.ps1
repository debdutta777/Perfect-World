param([string]$Steps='surfaces,meshes,level',[string]$Cams='')
$m='D:\PWWork\mahakaran'; Remove-Item "$m\chain.done" -ErrorAction SilentlyContinue
foreach ($s in $Steps.Split(',')) {
  foreach ($try in 1..4) {
    & "$m\ue.ps1" -What $s -Extra "PW_FAMILY=mahakaran,vehicle;PW_SHOTS=D:/PWWork/results/mahakaran/step5_place;PW_CAMERAS=$Cams"
    if (Test-Path "$m\ue_$s.json") { break }          # the shared cache server may just be going down with another editor: once more
    Start-Sleep 15
  }
  if (-not (Test-Path "$m\ue_$s.json")) { "chain stopped at $s" | Set-Content "$m\chain.done"; exit 1 }
}
"chain done $Steps" | Set-Content "$m\chain.done"
