param([string]$Tag = "r2")
# Rung 2: editor target compile of the D: clone, detached. Writes D:\PWWork\logs\<Tag>_rung2.log and <Tag>_rung2.done.
$env:TEMP = $env:TMP = 'D:\PWTemp'
Set-Location D:\Dev\PerfectWorld
$sha = (git rev-parse HEAD).Trim()
& "D:\Epic Games\UE_5.8\Engine\Build\BatchFiles\Build.bat" PerfectWorldEditor Win64 Development -Project="D:\Dev\PerfectWorld\PerfectWorld.uproject" -NoUBA -WaitMutex *> "D:\PWWork\logs\${Tag}_rung2.log"
Set-Content "D:\PWWork\logs\${Tag}_rung2.done" "exit $LASTEXITCODE sha $sha"
