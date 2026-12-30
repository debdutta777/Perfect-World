param([string]$Steps, [string]$Extra = '')
foreach ($s in $Steps.Split(',')) { & D:\PWWork\mahakaran\ue.ps1 -What $s -Extra $Extra; $j = "D:\PWWork\mahakaran\ue_$s.json"; if (-not (Test-Path $j)) { "chain stopped at $s" | Set-Content D:\PWWork\mahakaran\chain.done; exit 1 } }
"chain done $Steps" | Set-Content D:\PWWork\mahakaran\chain.done
