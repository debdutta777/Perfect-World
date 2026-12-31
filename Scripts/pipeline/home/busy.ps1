# Waits politely until nothing Unreal runs and no fresh hold file is there; leaves 15 s for the owner's window after our own last run.
param([switch]$Tests)
$hold = 'D:\PWWork\hold_editor_tests.txt'; $last = 'D:\PWWork\home\last_run.txt'
$busy = { ($Tests -and (Test-Path $hold) -and ((Get-Date) - (Get-Item $hold).LastWriteTime).TotalMinutes -lt 50) -or (Get-Process -Name 'UnrealEditor*', 'UnrealBuildTool', 'dotnet', 'UnrealPak', 'PerfectWorld*' -ErrorAction SilentlyContinue) }
if (Test-Path $last) { $gap = 15 - ((Get-Date) - (Get-Item $last).LastWriteTime).TotalSeconds; if ($gap -gt 0 -and $gap -le 15) { Start-Sleep -Seconds $gap } }
do { while (& $busy) { Start-Sleep -Milliseconds 150 }; Start-Sleep -Milliseconds 100 } while (& $busy)
