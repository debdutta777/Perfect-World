# Runs automation tests of w-school without a screen. tests.ps1 -Log t1 -Filters "PerfectWorld.TitleR5+PerfectWorld.TitleView"
param([string]$Log = 'tests', [Parameter(Mandatory)][string]$Filters)
$w = 'D:\PWWork\worktrees\w-school'; $m = 'D:\PWWork\schools'; $hold = 'D:\PWWork\hold_editor_tests.txt'
Remove-Item "$m\$Log.done", "$m\$Log.log" -ErrorAction SilentlyContinue
$busy = { ((Test-Path $hold) -and ((Get-Date) - (Get-Item $hold).LastWriteTime).TotalMinutes -lt 50) -or (Get-Process -Name 'UnrealEditor*', 'UnrealBuildTool', 'dotnet', 'UnrealPak', 'PerfectWorld*' -ErrorAction SilentlyContinue) }
do { while (& $busy) { Start-Sleep -Milliseconds 200 }; Start-Sleep -Milliseconds 150 } while (& $busy)
$p = Start-Process 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' -PassThru -WindowStyle Hidden -ArgumentList "`"$w\PerfectWorld.uproject`"",
    "-ExecCmds=`"Automation RunTests $Filters; Quit`"", '-unattended', '-nullrhi', '-nosplash', '-nosound', '-saveddirsuffix=acc_school_tests', "-abslog=$m\$Log.log", '-testexit="Automation Test Queue Empty"'
if (-not $p.WaitForExit(2400000)) { $p.Kill(); $p.WaitForExit() }
"exit $($p.ExitCode)" | Set-Content "$m\$Log.done"
