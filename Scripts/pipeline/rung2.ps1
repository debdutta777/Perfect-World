param([string]$Tag = "r2", [string]$Dir)
# Rung 2: editor target compile of <Dir> (default: the project folder), detached. Writes D:\PWWork\logs\<Tag>_rung2.log and <Tag>_rung2.done.
. "$PSScriptRoot\paths.ps1"
if (-not $Dir) { $Dir = $pw.project }
Set-Location -LiteralPath $Dir
$sha = (git rev-parse HEAD).Trim()
& "$($pw.engineRoot)\Engine\Build\BatchFiles\Build.bat" PerfectWorldEditor Win64 Development "-Project=$Dir\PerfectWorld.uproject" -NoUBA -WaitMutex *> "$logs\${Tag}_rung2.log"
Set-Content "$logs\${Tag}_rung2.done" "exit $LASTEXITCODE sha $sha"
