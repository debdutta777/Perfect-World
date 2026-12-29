# Restores the Visual Studio Build Tools that lived on D:, using the installer and instance record that survived on C:.
$pw = Get-Content -Raw (Join-Path $PSScriptRoot '..\..\pw_paths.json') | ConvertFrom-Json
$logs = Join-Path $pw.workRoot 'logs'; New-Item -ItemType Directory -Force $logs | Out-Null
$sw = [Diagnostics.Stopwatch]::StartNew()
$p = Start-Process 'C:\Program Files (x86)\Microsoft Visual Studio\Installer\setup.exe' -PassThru -Wait -ArgumentList 'repair', '--installPath', "`"$($pw.vsBuildTools)`"", '--passive', '--norestart', '--nocache'
Set-Content "$logs\vs_repair.done" "exit $($p.ExitCode) seconds $([int]$sw.Elapsed.TotalSeconds)"
Get-Content "$logs\vs_repair.done"
Get-ChildItem "$($pw.vsBuildTools)\VC\Tools\MSVC" -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Name
