# Several steps one after another: steps.ps1 'surfaces,meshes,level' [-Extra 'K=V']
param([string]$Steps, [string]$Extra = '')
$m = 'D:\PWWork\schools\campus'; Remove-Item "$m\steps.done" -ErrorAction SilentlyContinue
$Steps = $Steps.Trim("'", '"', ' '); foreach ($s in $Steps.Split(',')) { & "$PSScriptRoot\step.ps1" -What $s -Extra $Extra; if ((Get-Content "$m\ue_$s.done") -notmatch '^exit 0') { "stopped at $s" | Set-Content "$m\steps.done"; exit 1 } }
'ok' | Set-Content "$m\steps.done"
