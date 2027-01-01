# Takes pictures of every front-end screen with the editor build in -game mode (NOT evidence for a packaged game).
#   look.ps1 -Log look1 -Views 1920x1080,1280x720,1280x720@1.5
#   -Scenario ui_new_life walks New Life from the title to the first moment of play
# @1.5 is the 150% text size. Saves live in w-school\Saved_acc_<scenario>_*, never in the owner's folder.
param([string]$Log = 'look', [string]$Views = '1920x1080,1280x720,1280x720@1.5', [string]$Step = 'school_page', [string]$Scenario = 'ui_new_life')
$w = 'D:\PWWork\worktrees\w-school'; $m = 'D:\PWWork\schools'; $hold = 'D:\PWWork\hold_editor_tests.txt'
Remove-Item "$m\$Log.done", "$m\$Log.log" -ErrorAction SilentlyContinue
# A hold older than 50 minutes is a forgotten one, as in run_automation.ps1.
$busy = { ((Test-Path $hold) -and ((Get-Date) - (Get-Item $hold).LastWriteTime).TotalMinutes -lt 50) -or (Get-Process -Name 'UnrealEditor*', 'UnrealBuildTool', 'dotnet', 'UnrealPak', 'PerfectWorld*' -ErrorAction SilentlyContinue) }
foreach ($view in $Views.Split(',')) {
    $size, $scale = $view.Split('@'); $x, $y = $size.Split('x'); $name = $view.Replace('@', '_text')
    # The engine drops the dot from the folder name. Saves left from earlier runs would fill every slot.
    $saved = "$w\Saved_acc_${Scenario}_$($name.Replace('.', ''))"; if (Test-Path $saved) { Remove-Item $saved -Recurse -Force }
    $out = "D:\PWWork\results\schools\$Step\$name"; New-Item -ItemType Directory -Force $out | Out-Null; Remove-Item "$out\*" -Force
    Start-Sleep -Seconds 15 # room for the owner between our own runs
    do { while (& $busy) { Start-Sleep -Milliseconds 200 }; Start-Sleep -Milliseconds 150 } while (& $busy)
    $a = @("`"$w\PerfectWorld.uproject`"", '-game', '-RenderOffScreen', '-unattended', '-nosound', '-nosplash', '-windowed', "-ResX=$x", "-ResY=$y",
        "-saveddirsuffix=acc_${Scenario}_$name", "-log=${Scenario}_$name.log", ('-PWAcceptance=' + $Scenario), "-PWAcceptanceOut=$($out.Replace('\', '/'))",
        '-PWAcceptanceStart=new', '-PWAcceptanceSlot=0', '-PWAcceptanceClockWithoutFocus')
    if ($scale) { $a += "-ini:Engine:[/Script/Engine.UserInterfaceSettings]:ApplicationScale=$scale" }
    $p = Start-Process 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' -PassThru -ArgumentList $a
    if (-not $p.WaitForExit(900000)) { $p.Kill(); $p.WaitForExit(); "$view stopped after 15 minutes" | Add-Content "$m\$Log.log" }
    $r = if (Test-Path "$out\$Scenario.json") { Get-Content "$out\$Scenario.json" -Raw | ConvertFrom-Json }
    $bad = $r.steps | Where-Object { -not $_.ok } | Select-Object -First 1
    $line = if ($r) { "$view passed=$($r.passed) steps=$(@($r.steps).Count) of $(@($r.planned_steps).Count) $($bad.name) $($bad.detail)" } else { "$view exit=$($p.ExitCode) no report" }
    Add-Content "$m\$Log.log" $line
}
'finished' | Set-Content "$m\$Log.done"
