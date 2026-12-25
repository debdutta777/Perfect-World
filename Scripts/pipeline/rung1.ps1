param([string]$Worktree, [string]$BuildDir, [string]$Tag)
# Rung 1 for one worktree in a fresh build dir: configure, build, regenerate the content manifest, ctest.
# Writes D:\PWWork\logs\<Tag>_rung1.log and D:\PWWork\logs\<Tag>_rung1.done.
$env:TEMP = $env:TMP = 'D:\PWTemp'
$log = "D:\PWWork\logs\${Tag}_rung1.log"
& {
    cmake -S $Worktree -B $BuildDir -A x64
    cmake --build $BuildDir --config Release --parallel 6
    & "$BuildDir\Release\pwcontent.exe" manifest "$Worktree\Data\Content" "$Worktree\Data\Content\manifest.json"
    "manifest exit $LASTEXITCODE"
    ctest --test-dir $BuildDir -C Release --output-on-failure -j 4
} *> $log
Set-Content "D:\PWWork\logs\${Tag}_rung1.done" "done"
