param([string]$Tag, [string[]]$Branches, [string[]]$Scenarios)
# Unattended Unreal release pipeline; rerun with the same arguments after any power-off (stages in logs\auto_<Tag>.stages).
# Merges each branch onto the GitHub main line in its own worktree (CMake tail conflicts keep both), editor compile, push,
# package at that pinned commit, run every scenario (stale runner lock cleared), zip to release\PerfectWorld-<Tag>-Win64.zip.
$ErrorActionPreference = 'Continue'
. "$PSScriptRoot\paths.ps1"
# $clone is reset to the released commit, so it must never be the folder people edit.
$repo = $pw.project; $clone = $pw.releaseClone; $main = 'integrate/ui-phase1-lane-week'
if ((Test-Path $clone) -and ((Resolve-Path $clone).Path -eq (Resolve-Path $repo).Path)) { throw 'releaseClone must differ from project' }
if (-not (Test-Path "$clone\.git")) { git clone -q --no-checkout $repo $clone; if ($LASTEXITCODE) { throw 'could not create the release clone' } }
$wt = "$($pw.workRoot)\worktrees\w-rel-$Tag"; $ib = "integrate/rel-$Tag"
$stages = "$logs\auto_$Tag.stages"; $log = "$logs\auto_$Tag.log"; $doneFile = "$logs\auto_$Tag.done"
$lock = "$env:LOCALAPPDATA\Packages\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\LocalCache\Local\PerfectWorld\.pw-lane-acceptance.lock"
function Done($s) { (Test-Path $stages) -and ((Get-Content $stages) -contains $s) }
function Mark($s) { Add-Content $stages $s; Add-Content $log "$(Get-Date -Format s) done $s" }
function Fail($m) { Add-Content $log "$(Get-Date -Format s) FAIL $m"; Set-Content $doneFile "fail $m"; exit 1 }
Remove-Item $doneFile -ErrorAction SilentlyContinue
Get-ChildItem "$repo\.git" -Recurse -Filter index.lock -ErrorAction SilentlyContinue | Remove-Item -Force

if (-not (Done 'branch')) {
    if (-not (Test-Path "$wt\AGENTS.md")) {
        git -C $repo fetch -q origin $main; if ($LASTEXITCODE) { Fail "could not fetch $main" }
        git -C $repo worktree add -q -B $ib $wt "origin/$main"; if ($LASTEXITCODE) { Fail "could not create $wt" }
    }
    Mark 'branch'
}
foreach ($b in $Branches) {
    if (Done "merge $b") { continue }
    if (-not (git -C $repo rev-parse --verify --quiet "refs/heads/$b")) { Fail "merge ${b}: branch not found" }
    git -C $wt merge -q --no-edit $b 2>$null
    foreach ($f in @(git -C $wt diff --name-only --diff-filter=U)) {
        if ($f -eq 'CMakeLists.txt') { python "$PSScriptRoot\resolve_conflicts.py" "$wt\CMakeLists.txt" --both | Out-Null; git -C $wt add CMakeLists.txt }
        elseif ($f -eq 'Data/Content/manifest.json') { git -C $wt checkout --ours $f; git -C $wt add $f }
    }
    $u = git -C $wt diff --name-only --diff-filter=U
    if ($u) { Fail "merge $b conflicts: $u" }
    git -C $wt commit -q --no-edit 2>$null
    Mark "merge $b"
}
$sha = (git -C $wt rev-parse HEAD).Trim()
if (-not (Done "rung1 $sha")) {
    Remove-Item "$logs\r1_$($Tag)_rung1.done" -ErrorAction SilentlyContinue
    & "$PSScriptRoot\rung1.ps1" -Worktree $wt -BuildDir "$($pw.shortBuildRoot)pwr_$Tag" -Tag "r1_$Tag"
    $res = Get-Content "$logs\r1_$($Tag)_rung1.log" | Select-String 'tests passed|tests failed' | Select-Object -Last 1
    if ("$res" -notmatch '100% tests passed') {
        $bad = (Get-Content "$logs\r1_$($Tag)_rung1.log" | Select-String '\(Failed\)|error C' | Select-Object -First 6 | ForEach-Object { $_.Line.Trim() }) -join ' ; '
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
    & "$PSScriptRoot\rung2.ps1" -Tag "c_$Tag" -Dir $clone
    $r = Get-Content "$logs\c_$($Tag)_rung2.done"
    if ($r -notmatch '^exit 0') { Fail "compile: $r (see logs\c_$($Tag)_rung2.log)" }
    Mark "compile $sha"
}
if (-not (Done 'push')) {
    # A plain push is refused if the main line moved meanwhile. Stop then, never package a commit that is not on it.
    git -C $wt push -q origin "${sha}:refs/heads/$main"
    if ($LASTEXITCODE) { Fail "push of $sha to $main refused" }
    Set-Content "$logs\auto_$Tag.tip" $sha
    Mark 'push'
}
$tip = (Get-Content "$logs\auto_$Tag.tip").Trim(); $short = $tip.Substring(0, 7)
if (-not (Done "package $tip")) {
    git -C $clone fetch -q $wt $ib; git -C $clone checkout -q --detach $tip
    & "$PSScriptRoot\job_package_staged.ps1" -Tag "pk_$($Tag)_$short" -Dir $clone
    $r = Get-Content "$logs\pk_$($Tag)_$short.done"
    if ($r -notmatch '^exit 0') { Fail "package: $r" }
    Mark "package $tip"
}
$out = "$($pw.workRoot)\smoke\$($Tag)_$short"
foreach ($s in $Scenarios) {
    if (Done "scen $s $tip") { continue }
    if (Test-Path $lock) { if (-not (Get-Process PerfectWorld -ErrorAction SilentlyContinue)) { Remove-Item $lock -Force } }
    Remove-Item "$out\$s" -Recurse -Force -ErrorAction SilentlyContinue
    Set-Location $clone
    python Scripts/run_lane_acceptance.py --package "$($pw.packageRoot)\Windows" --commit $short --scenario $s --start new --out "$out\$s" --timeout-s 900 *> "$logs\$($Tag)_$s.txt"
    Mark "scen $s $tip"
}
if (-not (Done "zip $tip")) {
    python "$PSScriptRoot\zip_release.py" "$($pw.packageRoot)\Windows" "$($pw.workRoot)\release\PerfectWorld-$Tag-Win64.zip" *> "$logs\$($Tag)_zip.txt"
    Mark "zip $tip"
}
Set-Content $doneFile "ok $tip $out"
