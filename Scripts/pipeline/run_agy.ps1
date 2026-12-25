param([string]$Model = "gemini-4-argon-high", [string]$Worktree, [string]$Prompt, [string]$Result, [string]$Log, [string]$Mode = "auto", [string]$Effort = "high")
# Runs one Antigravity CLI (agy) job detached from the Claude session, so a session restart does not kill it. The agent reads its
# task from the prompt file. Writes the final answer to <Result> and "<Result>.done" with the exit code when finished.
# Never uses --dangerously-skip-permissions (project rule: no permission bypass).
$agy = Join-Path $env:LOCALAPPDATA "agy\bin\agy.exe"
Set-Location $Worktree
$task = "Your full task is in the file $Prompt - read it completely first, then do it in this working directory ($Worktree). When finished, reply with a concise report: files changed, what ran (with results), what did not run, and risks."
& $agy -p $task --model $Model --mode $Mode --effort $Effort --add-dir "D:\PWWork" --print-timeout 0s *> $Log
$code = $LASTEXITCODE
Get-Content $Log -Tail 120 | Where-Object { $_ -notmatch 'logging before google.Init' } | Set-Content -Path $Result -Encoding utf8
Set-Content -Path "$Result.done" -Value "exit $code"
