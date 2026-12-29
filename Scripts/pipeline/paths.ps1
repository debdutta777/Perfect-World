# Dot-source this first: . "$PSScriptRoot\paths.ps1"
# Machine paths live in Scripts\pw_paths.json, shared with the Python scripts. D: gets wiped, so work folders are recreated here.
$pw = Get-Content -Raw (Join-Path $PSScriptRoot '..\pw_paths.json') | ConvertFrom-Json
$logs = Join-Path $pw.workRoot 'logs'
New-Item -ItemType Directory -Force $logs, $pw.tempRoot | Out-Null
$env:TEMP = $env:TMP = $pw.tempRoot
