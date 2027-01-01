# Compiles the editor modules of w-school once, waiting politely first. Log: D:\PWWork\schools\campus\build.log
$w = 'D:\PWWork\worktrees\w-school'; $m = 'D:\PWWork\schools\campus'; Remove-Item "$m\build.done", "$m\build.log" -ErrorAction SilentlyContinue
& "$w\Scripts\pipeline\home\busy.ps1"
& 'D:\TOOLS\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat' PerfectWorldEditor Win64 Development "-Project=$w\PerfectWorld.uproject" -WaitMutex -NoHotReload -MaxParallelActions=6 2>&1 | Out-File -Encoding utf8 "$m\build.log"
"exit $LASTEXITCODE" | Set-Content "$m\build.done"
