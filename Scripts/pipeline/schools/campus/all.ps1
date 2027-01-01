# Build, then steps: all.ps1 'surfaces,meshes,level' [-Extra 'K=V;K=V']
param([string]$Steps = 'surfaces,meshes,level', [string]$Extra = '')
$m = 'D:\PWWork\schools\campus'; Remove-Item "$m\steps.done" -ErrorAction SilentlyContinue
& "$PSScriptRoot\build.ps1"
if ((Get-Content "$m\build.done") -ne 'exit 0') { 'build failed' | Set-Content "$m\steps.done"; exit 1 }
& "$PSScriptRoot\steps.ps1" $Steps -Extra $Extra
