# Offscreen game run of the Mahakaran level at 1920x1080: writes a CSV profile. Waits for other Unreal runs.
param([string]$Tag, [string]$Go = '')
$w = 'D:\PWWork\worktrees\w-renew'; $m = 'D:\PWWork\mahakaran'; Remove-Item "$m\frame_$Tag.done", "$m\frame_$Tag.smi" -ErrorAction SilentlyContinue
while (Get-Process -Name 'UnrealEditor*', 'UnrealBuildTool', 'dotnet', 'PerfectWorld*' -ErrorAction SilentlyContinue) { Start-Sleep -Milliseconds 400 }
$c = "`"$w\PerfectWorld.uproject`"", '/Game/_Staging/Mahakaran/L_Mahakaran', '-game', '-RenderOffscreen', '-windowed', '-ResX=1920', '-ResY=1080', '-ForceRes', '-unattended', '-nosplash', '-nosound', '-NoVSync', '-csvCaptureFrames=2500', '-ExitAfterCsvProfiling', "-ExecCmds=`"t.MaxFPS 0,r.VSync 0,r.ScreenPercentage 100$Go`"", "-abslog=$m\frame_$Tag.log"
$p = Start-Process 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList $c -PassThru
$t = Get-Date; $null = $p.Handle
while (-not $p.HasExited) { Start-Sleep 3; & nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader | Add-Content "$m\frame_$Tag.smi"; "$([int]($p.WorkingSet64/1MB)) MiB RAM" | Add-Content "$m\frame_$Tag.smi"; $p.Refresh(); if (((Get-Date) - $t).TotalSeconds -gt 240) { Stop-Process -Id $p.Id -Force; break } }
Push-Location $w; $d = git diff -U0 -- Config/DefaultEngine.ini | ? { $_ -match '^[+-][^+-]' }; if ($d) { git restore -- Config/DefaultEngine.ini }; Pop-Location
"exit $($p.ExitCode) seconds $([int]((Get-Date) - $t).TotalSeconds)" | Set-Content "$m\frame_$Tag.done"
