param([string]$N='7')
$m='D:\PWWork\home'; Remove-Item "$m\chain7.done" -ErrorAction SilentlyContinue
& "$m\build.ps1" -Log "b$N"; if ((Get-Content "$m\b$N.done") -ne 'exit 0') { 'build failed' | Set-Content "$m\chain7.done"; exit 1 }
& "$m\look.ps1" -Log "look$N" -Step "s$N"
foreach ($s in 'origins_seating_cameras','anindita_mira','doors_knock') { & "$m\look.ps1" -Log "$s$N" -Step "$s" -Scenario $s }
'done' | Set-Content "$m\chain7.done"
