param([string]$N='9', [string]$Scenarios='anindita_mira')
$m='D:\PWWork\home'; Remove-Item "$m\chain9.done" -ErrorAction SilentlyContinue
& "$m\build.ps1" -Log "b$N"; if ((Get-Content "$m\b$N.done") -ne 'exit 0') { 'build failed' | Set-Content "$m\chain9.done"; exit 1 }
foreach ($s in $Scenarios.Split(',')) { & "$m\look.ps1" -Log "$s$N" -Step "$s" -Scenario $s }
'done' | Set-Content "$m\chain9.done"
