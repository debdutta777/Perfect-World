# Walks and photographs the opening homes with the editor build in -game mode (NOT evidence for a packaged game).
#   look.ps1 -Log look1 -Step s1        scenario home_look; pictures and home_look.json in D:\PWWork\results\home\<step>
param([string]$Log = 'look', [string]$Step = 's1', [string]$Scenario = 'home_look', [string]$Extra = '')
$w = 'D:\PWWork\worktrees\w-home'; $m = 'D:\PWWork\home'
Remove-Item "$m\$Log.done", "$m\$Log.log" -ErrorAction SilentlyContinue
$saved = "$w\Saved_acc_$Scenario"; if (Test-Path $saved) { Remove-Item $saved -Recurse -Force }
$out = "D:\PWWork\results\home\$Step"; New-Item -ItemType Directory -Force $out | Out-Null; Remove-Item "$out\*" -Force
& "$m\busy.ps1" -Tests
Set-Location $w
$a = @("`"$w\PerfectWorld.uproject`"", '-game', '-RenderOffScreen', '-unattended', '-nosound', '-nosplash', '-windowed', '-ResX=1920', '-ResY=1080',
    "-saveddirsuffix=acc_$Scenario", "-abslog=$m\$Log.game.log", "-PWAcceptance=$Scenario", "-PWAcceptanceOut=$($out.Replace('\', '/'))",
    '-PWAcceptanceStart=new', '-PWAcceptanceSlot=0', '-PWAcceptanceClockWithoutFocus')
if ($Extra) { $a += $Extra.Split(' ') }
$gpu = Start-Process nvidia-smi -PassThru -WindowStyle Hidden -RedirectStandardOutput "$m\$Log.gpu.csv" -ArgumentList "--query-gpu=memory.used,memory.total,utilization.gpu,clocks.gr,pstate","--format=csv,noheader","-lms","500"
$p = Start-Process 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' -PassThru -ArgumentList $a
if (-not $p.WaitForExit(1200000)) { $p.Kill(); $p.WaitForExit(); 'stopped after 20 minutes' | Add-Content "$m\$Log.log" }
if ($gpu) { Stop-Process -Id $gpu.Id -ErrorAction SilentlyContinue }
Get-Date | Set-Content "$m\last_run.txt"
if (git diff -U0 -- Config/DefaultEngine.ini | ? { $_ -match '^[+-][^+-]' }) { git restore -- Config/DefaultEngine.ini }
$r = if (Test-Path "$out\$Scenario.json") { Get-Content "$out\$Scenario.json" -Raw | ConvertFrom-Json }
if ($r) { "passed=$($r.passed) steps=$(@($r.steps).Count) of $(@($r.planned_steps).Count)" | Add-Content "$m\$Log.log"; $r.steps | % { "$($_.ok) $($_.name) $($_.detail)" } | Add-Content "$m\$Log.log" }
"exit $($p.ExitCode)" | Set-Content "$m\$Log.done"
