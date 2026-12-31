# Builds the editor module of w-renew. Waits for any other Unreal build or editor first.
$w = 'D:\PWWork\worktrees\w-renew'; $m = 'D:\PWWork\mahakaran'; Remove-Item "$m\build.done", "$m\build.log" -ErrorAction SilentlyContinue
while (Get-Process -Name 'UnrealEditor*', 'UnrealBuildTool', 'dotnet', 'UnrealPak' -ErrorAction SilentlyContinue) { Start-Sleep -Milliseconds 700 }
& 'D:\TOOLS\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat' PerfectWorldEditor Win64 Development "-Project=$w\PerfectWorld.uproject" -WaitMutex -NoHotReload -MaxParallelActions=6 *> "$m\build.log"
"exit $LASTEXITCODE" | Set-Content "$m\build.done"
