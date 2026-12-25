param([string]$Tag, [string[]]$Branches, [string[]]$Scenarios)
# Unattended Unreal release pipeline; rerun with the same arguments after any power-off (stages in logs\auto_<Tag>.stages).
# Merges each branch into integrate/<Tag> (CMake tail conflicts keep both), editor compile, merge to integrate + push,
# package at that pinned commit, run every scenario (stale runner lock cleared), zip to release\PerfectWorld-<Tag>-Win64.zip.
$ErrorActionPreference = 'Continue'
$env:TEMP = $env:TMP = 'D:\PWTemp'
$repo = 'C:\Users\Administrator\Documents\GitHub\Perfect-World'; $clone = 'D:\Dev\PerfectWorld'
$wt = "D:\PWWork\worktrees\w-rel-$Tag"; $ib = "integrate/rel-$Tag"
$stages = "D:\PWWork\logs\auto_$Tag.stages"; $log = "D:\PWWork\logs\auto_$Tag.log"; $doneFile = "D:\PWWork\logs\auto_$Tag.done"
$lock = 'C:\Users\Administrator\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\LocalCache\Local\PerfectWorld\.pw-lane-acceptance.lock'
function Done($s) { (Test-Path $stages) -and ((Get-Content $stages) -contains $s) }
function Mark($s) { Add-Content $stages $s; Add-Content $log "$(Get-Date -Format s) done $s" }
function Fail($m) { Add-Content $log "$(Get-Date -Format s) FAIL $m"; Set-Content $doneFile "fail $m"; exit 1 }
Remove-Item $doneFile -ErrorAction SilentlyContinue
Get-ChildItem "$repo\.git" -Recurse -Filter index.lock -ErrorAction SilentlyContinue | Remove-Item -Force

if (-not (Done 'branch')) {
    if (-not (Test-Path "$wt\AGENTS.md")) { git -C $repo worktree add -q -B $ib $wt integrate/ui-phase1-lane-week }
    Mark 'branch'
}
foreach ($b in $Branches) {
    if (Done "merge $b") { continue }
    # Branches made in worktrees of the D: clone are unknown to the C: repo until fetched.
    if (-not (git -C $repo rev-parse --verify --quiet "refs/heads/$b")) { git -C $repo fetch -q $clone "${b}:${b}" 2>$null }
    if (-not (git -C $repo rev-parse --verify --quiet "refs/heads/$b")) { Fail "merge ${b}: branch not found in repo or clone" }
    git -C $wt merge -q --no-edit $b 2>$null
    foreach ($f in @(git -C $wt diff --name-only --diff-filter=U)) {
        if ($f -eq 'CMakeLists.txt') { python D:\PWWork\resolve_conflicts.py "$wt\CMakeLists.txt" --both | Out-Null; git -C $wt add CMakeLists.txt }
        elseif ($f -eq 'Data/Content/manifest.json') { git -C $wt checkout --ours $f; git -C $wt add $f }
    }
    $u = git -C $wt diff --name-only --diff-filter=U
    if ($u) { Fail "merge $b conflicts: $u" }
    git -C $wt commit -q --no-edit 2>$null
    Mark "merge $b"
}
$sha = (git -C $wt rev-parse HEAD).Trim()
if (-not (Done "rung1 $sha")) {
    Remove-Item "D:\PWWork\logs\r1_$($Tag)_rung1.done" -ErrorAction SilentlyContinue
    & D:\PWWork\rung1.ps1 -Worktree $wt -BuildDir "D:\pwr_$Tag" -Tag "r1_$Tag"
    $res = Get-Content "D:\PWWork\logs\r1_$($Tag)_rung1.log" | Select-String 'tests passed|tests failed' | Select-Object -Last 1
    if ("$res" -notmatch '100% tests passed') {
        $bad = (Get-Content "D:\PWWork\logs\r1_$($Tag)_rung1.log" | Select-String '\(Failed\)|error C' | Select-Object -First 6 | ForEach-Object { $_.Line.Trim() }) -join ' ; '
        Fail "rung1: $res :: $bad"
    }
    if (git -C $wt status --short Data/Content/manifest.json) { git -C $wt add Data/Content/manifest.json; git -C $wt commit -q -m "Regenerate the content manifest" }
    $sha = (git -C $wt rev-parse HEAD).Trim()
    Add-Content $log "$(Get-Date -Format s) rung1 $res"
    Mark "rung1 $sha"
}
if (-not (Done "compile $sha")) {
    git -C $clone fetch -q $wt $ib; git -C $clone checkout -q --detach FETCH_HEAD
    if (git -C $clone status --short | Where-Object { $_ -notmatch 'Config/Default(Engine|Input)\.ini' }) { git -C $clone restore --source=HEAD --staged --worktree -- . ':!Config/DefaultEngine.ini' }
    $bd = "$clone\Intermediate\Build\Win64"
    Remove-Item "$bd\UnrealEditor\Inc\PerfectWorld\UHT", "$bd\UnrealGame\Inc\PerfectWorld\UHT" -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item "$bd\x64\PerfectWorld\Development\Makefile.bin", "$bd\x64\PerfectWorldEditor\Development\Makefile.bin" -Force -ErrorAction SilentlyContinue
    & D:\PWWork\rung2.ps1 -Tag "c_$Tag"
    $r = Get-Content "D:\PWWork\logs\c_$($Tag)_rung2.done"
    if ($r -notmatch '^exit 0') { Fail "compile: $r (see logs\c_$($Tag)_rung2.log)" }
    Mark "compile $sha"
}
if (-not (Done 'push')) {
    git -C $repo merge -q --no-ff -m "Merge $ib ($($Branches -join ', ')): editor compiled" $ib
    $u = git -C $repo diff --name-only --diff-filter=U
    if ($u) { Fail "integrate merge conflicts: $u" }
    git -C $repo push -q origin integrate/ui-phase1-lane-week
    Set-Content "D:\PWWork\logs\auto_$Tag.tip" (git -C $repo rev-parse HEAD).Trim()
    Mark 'push'
}
$tip = (Get-Content "D:\PWWork\logs\auto_$Tag.tip").Trim(); $short = $tip.Substring(0, 7)
if (-not (Done "package $tip")) {
    git -C $clone fetch -q $repo integrate/ui-phase1-lane-week; git -C $clone checkout -q --detach $tip
    & D:\PWWork\job_package_staged.ps1 -Tag "pk_$($Tag)_$short"
    $r = Get-Content "D:\PWWork\logs\pk_$($Tag)_$short.done"
    if ($r -notmatch '^exit 0') { Fail "package: $r" }
    Mark "package $tip"
}
$out = "D:\PWWork\smoke\$($Tag)_$short"
foreach ($s in $Scenarios) {
    if (Done "scen $s $tip") { continue }
    if (Test-Path $lock) { if (-not (Get-Process PerfectWorld -ErrorAction SilentlyContinue)) { Remove-Item $lock -Force } }
    Remove-Item "$out\$s" -Recurse -Force -ErrorAction SilentlyContinue
    Set-Location $clone
    python Scripts/run_lane_acceptance.py --package D:\PWBuilds\Windows --commit $short --scenario $s --start new --out "$out\$s" --timeout-s 900 *> "D:\PWWork\logs\$($Tag)_$s.txt"
    Mark "scen $s $tip"
}
if (-not (Done "zip $tip")) {
    python D:\PWWork\zip_release.py D:\PWBuilds\Windows "D:\PWWork\release\PerfectWorld-$Tag-Win64.zip" *> "D:\PWWork\logs\$($Tag)_zip.txt"
    Mark "zip $tip"
}
Set-Content $doneFile "ok $tip $out"
