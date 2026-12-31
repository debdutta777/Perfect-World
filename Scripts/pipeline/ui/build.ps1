# Builds the editor module of w-ui. Waits politely for any other Unreal build, editor or package first.
param([string]$Log = 'build')
$w = 'D:\PWWork\worktrees\w-ui'; $m = 'D:\PWWork\ui_design\build'; Remove-Item "$m\$Log.done", "$m\$Log.log" -ErrorAction SilentlyContinue
$busy = { Get-Process -Name 'UnrealEditor*', 'UnrealBuildTool', 'dotnet', 'UnrealPak' -ErrorAction SilentlyContinue }
do { while (& $busy) { Start-Sleep -Milliseconds 200 }; Start-Sleep -Milliseconds 150 } while (& $busy)
"started $(Get-Date)" | Set-Content "$m\$Log.started"
& 'D:\TOOLS\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat' PerfectWorldEditor Win64 Development "-Project=$w\PerfectWorld.uproject" -WaitMutex -NoHotReload -MaxParallelActions=6 *> "$m\$Log.log"
"exit $LASTEXITCODE" | Set-Content "$m\$Log.done"
