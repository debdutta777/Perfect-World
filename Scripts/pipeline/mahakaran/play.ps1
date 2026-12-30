# Starts the Mahakaran / Lal Dighi level to walk in, in a window. Close it with Esc twice, Alt+F4 or the window's X.
param([switch]$Dusk)
$w = 'D:\PWWork\worktrees\w-renew'; $m = 'D:\PWWork\mahakaran'; $map = '/Game/_Staging/Mahakaran/L_Mahakaran' + $(if ($Dusk) { '_Dusk' })
if (Get-Process -Name 'UnrealBuildTool' -ErrorAction SilentlyContinue) { Write-Host 'Another Unreal build is running. The game will start, but slowly.' }
Write-Host 'Starting. The first picture takes about a minute. W A S D walk, Shift run, Space jump, E doors, V camera, Esc twice to leave.'
$p = Start-Process 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' -PassThru -ArgumentList "`"$w\PerfectWorld.uproject`"", $map, '-game', '-windowed', '-ResX=1600', '-ResY=900', '-nosplash', "-abslog=$m\play.log"
$null = $p.Handle; $p.WaitForExit()
Push-Location $w; git diff --quiet -- Config/DefaultEngine.ini; if ($LASTEXITCODE) { git restore -- Config/DefaultEngine.ini }; Pop-Location
Write-Host "Closed, exit code $($p.ExitCode)."
