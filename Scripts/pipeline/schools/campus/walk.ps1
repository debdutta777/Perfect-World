# The scripted walk in a real (uncooked) game run, offscreen: walk.ps1 -Part tour. The route is D:\PWWork\schools\campus\route_<part>.txt (routes.py). Writes D:\PWWork\results\schools\lalkuthi\walk\<part>.
# Zen, the store of built meshes, gets a port of its own: another project's editor on the usual port 8558 closes ours, and every mesh then falls apart.
param([string]$Part = 'tour', [string]$School = 'lalkuthi', [string]$Out = '', [int]$Limit = 1500, [string]$Exec = '', [int]$Fps = 60)
$w = 'D:\PWWork\worktrees\w-school'; $m = 'D:\PWWork\schools\campus'; if (-not $Out) { $Out = "D:\PWWork\results\schools\$School\walk" }; $o = "$Out\$Part"
$name = 'L_' + $School.Substring(0, 1).ToUpper() + $School.Substring(1); if ($School -ne 'lalkuthi') { $Part = "${School}_$Part" }; Remove-Item "$m\walk_$Part.done" -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $o | Out-Null; Remove-Item "$o\*" -ErrorAction SilentlyContinue
& "$w\Scripts\pipeline\home\busy.ps1"
$c = "`"$w\PerfectWorld.uproject`"", "/Game/_Staging/Schools/$name", '-game', '-RenderOffscreen', '-windowed', '-ResX=1920', '-ResY=1080', '-ForceRes', '-unattended', '-nosplash', '-nosound', "-PWPlaceWalk=$($o -replace '\\','/')", "-PWPlaceRoute=$($m -replace '\\','/')/route_$Part.txt", "-ExecCmds=`"t.MaxFPS $Fps,r.VSync 0$Exec`"", "-abslog=$m\walk_$Part.log", '-ini:Engine:[Zen.AutoLaunch]:DesiredPort=8668'
$t = Get-Date; $p = Start-Process 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList $c -PassThru; $null = $p.Handle; $kill = ''
if (-not $p.WaitForExit($Limit * 1000)) { Stop-Process -Id $p.Id -Force; $kill = 'stopped by the time limit' }
Get-Date | Set-Content 'D:\PWWork\home\last_run.txt'
Push-Location $w; $d = git diff -U0 -- Config/DefaultEngine.ini | ? { $_ -match '^[+-][^+-]' }
if ($d -and -not ($d | ? { $_ -notmatch 'AndroidFileServer|^\+(bEnable|bAllow|bInclude|bUse|Security|Connection|External|Manual)' })) { git restore -- Config/DefaultEngine.ini }; Pop-Location
"exit $($p.ExitCode) seconds $([int]((Get-Date) - $t).TotalSeconds) $kill" | Set-Content "$m\walk_$Part.done"
