# Automation tests of w-home without a screen. tests.ps1 -Log t1 -Filters "PerfectWorld.Lane+PerfectWorld.Door"
param([string]$Log = 'tests', [Parameter(Mandatory)][string]$Filters)
$w = 'D:\PWWork\worktrees\w-home'; $m = 'D:\PWWork\home'
Remove-Item "$m\$Log.done", "$m\$Log.log" -ErrorAction SilentlyContinue
& "$m\busy.ps1" -Tests
Set-Location $w
$p = Start-Process 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' -PassThru -WindowStyle Hidden -ArgumentList "`"$w\PerfectWorld.uproject`"",
    "-ExecCmds=`"Automation RunTests $Filters; Quit`"", '-unattended', '-nullrhi', '-nosplash', '-nosound', '-saveddirsuffix=acc_home_tests', "-abslog=$m\$Log.log", '-testexit="Automation Test Queue Empty"'
if (-not $p.WaitForExit(2400000)) { $p.Kill(); $p.WaitForExit() }
Get-Date | Set-Content "$m\last_run.txt"
if (git diff -U0 -- Config/DefaultEngine.ini | ? { $_ -match '^[+-][^+-]' }) { git restore -- Config/DefaultEngine.ini }
$t = Select-String -Path "$m\$Log.log" -Pattern 'Test Completed. Result=\{(\w+)\} Name=\{(.*?)\} Path=\{(.*?)\}'
$n = $t | Group-Object { $_.Matches[0].Groups[1].Value } | % { "$($_.Name)=$($_.Count)" }
@("exit $($p.ExitCode) $($n -join ' ')") + ($t | ? { $_.Matches[0].Groups[1].Value -ne 'Success' } | % { $_.Matches[0].Groups[3].Value }) | Set-Content "$m\$Log.done"
