param([string]$Model, [string]$Worktree, [string]$Prompt, [string]$Result, [string]$Log, [string]$Effort = "medium", [string]$Sandbox = "workspace-write")
# Runs one Codex exec detached from the Claude session, so a session restart does not kill it. Writes "<Result>.done" with
# the exit code when finished.
$codex = (Get-ChildItem "$env:LOCALAPPDATA\OpenAI\Codex\bin" -Recurse -Filter codex.exe | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
Get-Content $Prompt -Raw | & $codex exec -m $Model -c "model_reasoning_effort=`"$Effort`"" -s $Sandbox -C $Worktree -o $Result - *> $Log
Set-Content -Path "$Result.done" -Value "exit $LASTEXITCODE"
