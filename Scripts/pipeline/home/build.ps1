# Builds the editor module of w-home. build.ps1 -Log b1
param([string]$Log = 'build')
$w = 'D:\PWWork\worktrees\w-home'; $m = 'D:\PWWork\home'; Remove-Item "$m\$Log.done", "$m\$Log.log" -ErrorAction SilentlyContinue
& "$m\busy.ps1"
& 'D:\TOOLS\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat' PerfectWorldEditor Win64 Development "-Project=$w\PerfectWorld.uproject" -WaitMutex -NoHotReload -MaxParallelActions=6 2>&1 | Out-File -Encoding utf8 "$m\$Log.log"
$code = $LASTEXITCODE; Get-Date | Set-Content "$m\last_run.txt"
"exit $code" | Set-Content "$m\$Log.done"
