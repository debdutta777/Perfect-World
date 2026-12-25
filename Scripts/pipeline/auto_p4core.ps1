# Unattended Phase 4 core pipeline; rerun after any power-off (stages in D:\PWWork\logs\auto_p4core.stages).
# For each branch in order: merge integrate into it (CMake tail conflicts keep both; manifest regenerated),
# Rung 1 in its build dir, and on 100% merge into integrate and push. Stops at the first failure.
$ErrorActionPreference = 'Continue'
$env:TEMP = $env:TMP = 'D:\PWTemp'
$repo = 'C:\Users\Administrator\Documents\GitHub\Perfect-World'
$stages = 'D:\PWWork\logs\auto_p4core.stages'; $log = 'D:\PWWork\logs\auto_p4core.log'
function Done($s) { (Test-Path $stages) -and ((Get-Content $stages) -contains $s) }
function Mark($s) { Add-Content $stages $s; Add-Content $log "$(Get-Date -Format s) done $s" }
function Fail($m) { Add-Content $log "$(Get-Date -Format s) FAIL $m"; Set-Content 'D:\PWWork\logs\auto_p4core.done' "fail $m"; exit 1 }
Remove-Item 'D:\PWWork\logs\auto_p4core.done' -ErrorAction SilentlyContinue
$plan = @(
    @{ Tag = 'p403'; Wt = 'D:\PWWork\worktrees\w-p403'; Branch = 'core/p403-exam-scoring'; Dir = 'D:\pwp403'; Msg = 'P4-03 exam scoring and explainable results (GPT-6.1 sol)' },
    @{ Tag = 'p404'; Wt = 'D:\PWWork\worktrees\w-p404'; Branch = 'content/p404-exam-pack'; Dir = 'D:\pwp404'; Msg = 'P4-04/04b several scenarios per tower route and six exam encounters (Gemini 4 Argon content, GPT-6.1 sol core)' },
    @{ Tag = 'p402'; Wt = 'D:\PWWork\worktrees\w-p402'; Branch = 'core/p402-exam-state'; Dir = 'D:\pwp402'; Msg = 'P4-02 the tower examination as world state; save schema 13 / hash 10 (Claude Opus)' }
)
foreach ($o in $plan) {
    if (Done "merged $($o.Tag)") { continue }
    $wt = $o.Wt
    Get-ChildItem "$repo\.git\worktrees" -Recurse -Filter index.lock -ErrorAction SilentlyContinue | Remove-Item -Force
    if (git -C $wt status --short | Where-Object { $_ -match '^(UU|AA)' }) { git -C $wt merge --abort 2>$null }
    $dirty = git -C $wt status --short | Where-Object { $_ -notmatch 'notes\.md|manifest\.json|^\?\? b/' }
    if ($dirty) { git -C $wt add Source Tests Data Docs CMakeLists.txt 2>$null; git -C $wt commit -q -m "$($o.Msg): integration fixes" 2>$null }
    git -C $wt checkout -- Data/Content/manifest.json 2>$null
    git -C $wt merge -q --no-edit integrate/ui-phase1-lane-week 2>$null
    $u = @(git -C $wt diff --name-only --diff-filter=U)
    foreach ($f in $u) {
        if ($f -eq 'CMakeLists.txt') { python D:\PWWork\resolve_conflicts.py "$wt\CMakeLists.txt" --both | Out-Null; git -C $wt add CMakeLists.txt }
        elseif ($f -eq 'Data/Content/manifest.json') { git -C $wt checkout --ours $f; git -C $wt add $f }
    }
    $u = git -C $wt diff --name-only --diff-filter=U
    if ($u) { Fail "$($o.Tag) merge conflicts: $u" }
    git -C $wt commit -q --no-edit 2>$null
    Remove-Item "D:\PWWork\logs\$($o.Tag)_rung1.done" -ErrorAction SilentlyContinue
    & D:\PWWork\rung1.ps1 -Worktree $wt -BuildDir $o.Dir -Tag $o.Tag
    $res = Get-Content "D:\PWWork\logs\$($o.Tag)_rung1.log" | Select-String 'tests passed|tests failed' | Select-Object -Last 1
    if ("$res" -notmatch '100% tests passed') {
        $bad = (Get-Content "D:\PWWork\logs\$($o.Tag)_rung1.log" | Select-String '\(Failed\)|error C' | Select-Object -First 6 | ForEach-Object { $_.Line.Trim() }) -join ' ; '
        Fail "$($o.Tag) rung1: $res :: $bad"
    }
    if (git -C $wt status --short Data/Content/manifest.json) { git -C $wt add Data/Content/manifest.json; git -C $wt commit -q -m "Regenerate the content manifest" }
    $count = ("$res" -replace '.*out of ', '').Trim()
    git -C $repo merge -q --no-ff -m "Merge $($o.Branch): $($o.Msg); Rung 1 $count/$count" $o.Branch
    $u = git -C $repo diff --name-only --diff-filter=U
    if ($u) { Fail "$($o.Tag) integrate merge conflicts: $u" }
    git -C $repo push -q origin integrate/ui-phase1-lane-week
    Mark "merged $($o.Tag)"
}
Set-Content 'D:\PWWork\logs\auto_p4core.done' 'ok'
