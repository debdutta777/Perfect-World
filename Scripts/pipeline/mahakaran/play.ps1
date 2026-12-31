# Starts the Mahakaran / Lal Dighi level to walk in, in a window. Close it with Esc twice, Alt+F4 or the window's X.
param([int]$Width = 1600, [int]$Height = 900, [int]$Detail = 100, [string]$Extra = " ")   # -Detail 75 draws fewer pixels and runs faster
$w = 'D:\PWWork\worktrees\w-renew'; $m = 'D:\PWWork\mahakaran'; $ue = 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
if (Get-Process -Name 'UnrealEditor*', 'UnrealBuildTool', 'dotnet' -ErrorAction SilentlyContinue) { Write-Host 'Another Unreal program is running. The game will start, but slowly.' }
Write-Host 'Starting. The first picture takes about a minute. W A S D walk, Shift run, Space jump, E doors, V camera, F1 keys, Esc twice to leave.'
$p = Start-Process $ue -PassThru -ArgumentList "`"$w\PerfectWorld.uproject`"", '/Game/_Staging/Mahakaran/L_Mahakaran', '-game', '-windowed', "-ResX=$Width", "-ResY=$Height", '-nosplash', "-ExecCmds=`"r.ScreenPercentage $Detail`"", "-abslog=$m\play.log", $Extra
$null = $p.Handle; $p.WaitForExit()
Push-Location $w; git diff --quiet -- Config/DefaultEngine.ini; if ($LASTEXITCODE) { git restore -- Config/DefaultEngine.ini }; Pop-Location
Write-Host "Closed, exit code $($p.ExitCode)."
