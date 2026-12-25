param([string]$Filters, [string]$LogName)
# Runs Unreal automation headless, detached from the Claude session. Writes D:\PWWork\logs\<LogName>.done when finished.
$env:TEMP = 'D:\PWTemp'; $env:TMP = 'D:\PWTemp'
$e = "D:\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$p = Start-Process -FilePath $e -ArgumentList "D:\Dev\PerfectWorld\PerfectWorld.uproject", "-ExecCmds=`"Automation RunTests $Filters; Quit`"", "-unattended", "-nullrhi", "-nosplash", "-nosound", "-testexit=`"Automation Test Queue Empty`"", "-log=$LogName.log" -NoNewWindow -Wait -PassThru
Set-Content -Path "D:\PWWork\logs\$LogName.done" -Value "exit $($p.ExitCode)"
