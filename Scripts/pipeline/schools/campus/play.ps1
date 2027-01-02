# Starts one school of 2042 to walk in, in a window: play.ps1 -School rajhansa. Close it with Esc twice, Alt+F4 or the window's X.
# Zen, the store of built meshes, gets a port of its own: another project's editor on the usual port 8558 closes ours, and every mesh then falls apart.
param([string]$School = 'lalkuthi', [int]$Width = 1920, [int]$Height = 1080, [int]$Detail = 0, [string]$Extra = " ")
$w = 'D:\PWWork\worktrees\w-school'; $m = 'D:\PWWork\schools\campus'; $ue = 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
if (Get-Process -Name 'UnrealEditor*', 'UnrealBuildTool', 'dotnet' -ErrorAction SilentlyContinue) { Write-Host 'Another Unreal program is running. The game will start, but slowly.' }
Write-Host 'Starting. The first picture takes about a minute. W A S D walk, Shift run, Space jump, E doors and lifts, V camera, T day / golden evening / rainy night, right mouse button for a close look, F1 keys, Esc twice to leave.'
$p = Start-Process $ue -PassThru -ArgumentList "`"$w\PerfectWorld.uproject`"", "/Game/_Staging/Schools/L_$($School.Substring(0, 1).ToUpper() + $School.Substring(1))", '-game', '-windowed', "-ResX=$Width", "-ResY=$Height", '-nosplash', "-ExecCmds=`"r.ScreenPercentage $Detail`"", "-abslog=$m\play.log", '-ini:Engine:[Zen.AutoLaunch]:DesiredPort=8668', $Extra
$null = $p.Handle; $p.WaitForExit()
Push-Location $w; $d = git diff -U0 -- Config/DefaultEngine.ini | ? { $_ -match '^[+-][^+-]' }
if ($d -and -not ($d | ? { $_ -notmatch 'AndroidFileServer|^\+(bEnable|bAllow|bInclude|bUse|Security|Connection|External|Manual)' })) { git restore -- Config/DefaultEngine.ini }; Pop-Location
Write-Host "Closed, exit code $($p.ExitCode)."
