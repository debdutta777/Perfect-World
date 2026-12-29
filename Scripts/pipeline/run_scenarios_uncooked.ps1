param([Parameter(Mandatory)][string]$Jobs, [Parameter(Mandatory)][string]$Tag, [int]$MinFreeGB = 6, [int]$TimeoutMinutes = 12)
# Plays acceptance scenarios with the editor build in -game mode: quicker than packaging, but NOT evidence for a packaged game.
#   run_scenarios_uncooked.ps1 -Tag bell -Jobs "save_restart:new,save_restart:continue,traffic_round7:new"
# "continue" uses the save its own "new" half left behind. Saves live in Saved_acc_<Tag>_<scenario>, never in the owner's Saved folder.
# Waits while other test editors hold the PC or while less than MinFreeGB of memory can be committed.
. "$PSScriptRoot\paths.ps1"
$exe = "$($pw.engineRoot)\Engine\Binaries\Win64\UnrealEditor.exe"
$hold = "$($pw.workRoot)\hold_editor_tests.txt"
$bad = 0
foreach ($job in $Jobs.Split(',')) {
    $name, $start = $job.Split(':')
    while ((Test-Path $hold) -or ((Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory / 1MB) -lt $MinFreeGB) { Start-Sleep 15 }
    $out = "$($pw.workRoot)\results\$Tag\$name\$start"
    New-Item -ItemType Directory -Force $out | Out-Null
    $report = "$out\$name.json"
    Remove-Item $report -ErrorAction SilentlyContinue
    $began = Get-Date
    $p = Start-Process $exe -PassThru -ArgumentList "`"$($pw.project)\PerfectWorld.uproject`"", '-game', '-RenderOffScreen', '-unattended', '-nosound', '-nosplash',
        '-windowed', '-ResX=1280', '-ResY=720', "-saveddirsuffix=acc_${Tag}_$name", "-log=${Tag}_${name}_$start.log", "-PWAcceptance=$name",
        "-PWAcceptanceOut=$($out.Replace('\', '/'))", "-PWAcceptanceStart=$start", '-PWAcceptanceSlot=0', '-PWAcceptanceClockWithoutFocus'
    $late = -not $p.WaitForExit($TimeoutMinutes * 60000)
    if ($late) { $p.Kill(); $p.WaitForExit() }
    $passed = $false
    $words = if (Test-Path $report) {
        $r = Get-Content $report -Raw | ConvertFrom-Json
        $steps = @($r.steps)
        $failed = $steps | Where-Object { -not $_.ok } | Select-Object -First 1
        $passed = [bool]$r.passed
        "passed=$($r.passed) steps=$($steps.Count) of $(@($r.planned_steps).Count) $(if ($failed) { "stopped at $($failed.name): $($failed.detail)" })"
    } else { 'no report' }
    if ($late -or -not $passed) { $bad++ }
    "{0} exit={1} late={2} {3:N0}s {4}" -f $job, $p.ExitCode, $late, ((Get-Date) - $began).TotalSeconds, $words
}
exit $bad
