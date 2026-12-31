while (-not (Test-Path D:\PWWork\mahakaran\tests.done)) { Start-Sleep 2 }
$m = 'D:\PWWork\mahakaran'; Remove-Item "$m\again.done" -ErrorAction SilentlyContinue
foreach ($p in 'tank', 'pushes', 'locked') { & "$m\walk.ps1" -Part $p }
while (Get-Process -Name 'UnrealEditor*', 'UnrealBuildTool', 'dotnet' -ErrorAction SilentlyContinue) { Start-Sleep -Milliseconds 700 }
& "$m\play.ps1" -Extra '-RenderOffscreen -unattended -nosound -PWPlaceWalk=D:/PWWork/results/mahakaran/step4_play/play -PWPlaceRoute=D:/PWWork/mahakaran/route_play.txt' *> "$m\again.log"
'done' | Set-Content "$m\again.done"
