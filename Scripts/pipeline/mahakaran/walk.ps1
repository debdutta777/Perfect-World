# The scripted walk in a real game run, offscreen: walk.ps1 -Part all|tour|tank|jumps|pushes|locked. Writes D:\PWWork\results\mahakaran\step4_play\<part>.
param([string]$Part = 'all', [string]$Out = 'D:\PWWork\results\mahakaran\step4_play', [int]$Limit = 1500, [string]$Exec = '', [int]$Fps = 60)
$w = 'D:\PWWork\worktrees\w-renew'; $m = 'D:\PWWork\mahakaran'; $o = "$Out\$Part"; Remove-Item "$m\walk_$Part.done" -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $o | Out-Null; Remove-Item "$o\*" -ErrorAction SilentlyContinue
while (Get-Process -Name 'UnrealEditor*', 'UnrealBuildTool', 'dotnet', 'PerfectWorld*' -ErrorAction SilentlyContinue) { Start-Sleep -Milliseconds 700 }
$c = "`"$w\PerfectWorld.uproject`"", '/Game/_Staging/Mahakaran/L_Mahakaran', '-game', '-RenderOffscreen', '-windowed', '-ResX=1920', '-ResY=1080', '-ForceRes', '-unattended', '-nosplash', '-nosound', "-PWPlaceWalk=$($o -replace '\\','/')", "-PWPlaceRoute=$($m -replace '\\','/')/route_$Part.txt", "-ExecCmds=`"t.MaxFPS $Fps,r.VSync 0$Exec`"", "-abslog=$m\walk_$Part.log"
$t = Get-Date; $p = Start-Process 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList $c -PassThru; $null = $p.Handle; $kill = ''
if (-not $p.WaitForExit($Limit * 1000)) { Stop-Process -Id $p.Id -Force; $kill = 'stopped by the time limit' }
Push-Location $w; git diff --quiet -- Config/DefaultEngine.ini; if ($LASTEXITCODE) { git restore -- Config/DefaultEngine.ini }; Pop-Location
"exit $($p.ExitCode) seconds $([int]((Get-Date) - $t).TotalSeconds) $kill" | Set-Content "$m\walk_$Part.done"
