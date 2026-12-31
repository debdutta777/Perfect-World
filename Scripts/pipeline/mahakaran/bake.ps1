# Build, then the Unreal steps, one after another: bake.ps1 -Steps 'surfaces,meshes,level' -Extra 'K=V;K=V' [-NoBuild]
param([string]$Steps = 'surfaces,meshes,level', [string]$Extra = '', [switch]$NoBuild)
$m = 'D:\PWWork\mahakaran'; Remove-Item "$m\chain.done" -ErrorAction SilentlyContinue
if (-not $NoBuild) { & "$m\build.ps1"; if ((Get-Content "$m\build.done") -ne 'exit 0') { 'build failed' | Set-Content "$m\chain.done"; exit 1 } }
& "$m\chain.ps1" -Steps $Steps -Extra $Extra
