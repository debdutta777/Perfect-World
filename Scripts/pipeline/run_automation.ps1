param([string]$Filters, [string]$LogName, [string]$Dir)
# Runs Unreal automation headless, detached from the Claude session. Writes D:\PWWork\logs\<LogName>.done when finished.
. "$PSScriptRoot\paths.ps1"
if (-not $Dir) { $Dir = $pw.project }
$e = "$($pw.engineRoot)\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$p = Start-Process -FilePath $e -ArgumentList "`"$Dir\PerfectWorld.uproject`"", "-ExecCmds=`"Automation RunTests $Filters; Quit`"", "-unattended", "-nullrhi", "-nosplash", "-nosound", "-testexit=`"Automation Test Queue Empty`"", "-log=$LogName.log" -NoNewWindow -Wait -PassThru
Set-Content -Path "$logs\$LogName.done" -Value "exit $($p.ExitCode)"
