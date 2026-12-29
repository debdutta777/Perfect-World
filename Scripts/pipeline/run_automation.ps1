param([string]$Filters, [string]$LogName, [string]$Dir)
# Runs Unreal automation headless, detached from the Claude session. Writes D:\PWWork\logs\<LogName>.done when finished.
. "$PSScriptRoot\paths.ps1"
if (-not $Dir) { $Dir = $pw.project }
$e = "$($pw.engineRoot)\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
# Another project may be using this PC's memory: wait while the hold file exists and is less than 50 minutes old.
$hold = "$($pw.workRoot)\hold_editor_tests.txt"
while ((Test-Path $hold) -and ((Get-Date) - (Get-Item $hold).LastWriteTime).TotalMinutes -lt 50) {
    Set-Content "$logs\$LogName.waiting" "waiting since $((Get-Item $hold).LastWriteTime): $(Get-Content $hold -Raw)"
    Start-Sleep 10
}
Remove-Item "$logs\$LogName.waiting" -ErrorAction SilentlyContinue
$p = Start-Process -FilePath $e -ArgumentList "`"$Dir\PerfectWorld.uproject`"", "-ExecCmds=`"Automation RunTests $Filters; Quit`"", "-unattended", "-nullrhi", "-nosplash", "-nosound", "-testexit=`"Automation Test Queue Empty`"", "-log=$LogName.log" -NoNewWindow -Wait -PassThru
Set-Content -Path "$logs\$LogName.done" -Value "exit $($p.ExitCode)"
