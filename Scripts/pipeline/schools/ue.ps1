# Compiles the editor modules of w-school once, waiting politely first.
param([string]$Log = 'ue1')
$w = 'D:\PWWork\worktrees\w-school'; $m = 'D:\PWWork\schools'; Remove-Item "$m\$Log.done", "$m\$Log.log" -ErrorAction SilentlyContinue
& 'D:\PWWork\worktrees\w-school\Scripts\pipeline\home\busy.ps1'
& 'D:\TOOLS\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat' PerfectWorldEditor Win64 Development "-Project=$w\PerfectWorld.uproject" -WaitMutex -NoHotReload -MaxParallelActions=6 2>&1 | Out-File -Encoding utf8 "$m\$Log.log"
"exit $LASTEXITCODE" | Set-Content "$m\$Log.done"
