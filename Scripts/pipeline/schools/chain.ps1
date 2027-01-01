param([string]$N, [string]$Filters = '', [string]$Views = '')
$s = 'D:\PWWork\worktrees\w-school\Scripts\pipeline\schools'; $m = 'D:\PWWork\schools'
Remove-Item "$m\chain_$N.done" -ErrorAction SilentlyContinue
& "$s\ue.ps1" -Log "ue_$N"
if ((Get-Content "$m\ue_$N.done") -eq 'exit 0') {
  if ($Filters) { Start-Sleep 15; & "$s\tests.ps1" -Log "t_$N" -Filters $Filters }
  if ($Views) { & "$s\look.ps1" -Log "look_$N" -Views $Views }
}
'finished' | Set-Content "$m\chain_$N.done"
