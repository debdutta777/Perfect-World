# The game's own Unreal tests that touch the player, doors, stairs and the map, headless: tests.ps1 [-Set A+B]
param([string]$Set = 'PerfectWorld.Door+PerfectWorld.LaneStair+PerfectWorld.Home+PerfectWorld.Furniture+PerfectWorld.Minimap+PerfectWorld.LaneEnds+PerfectWorld.NpcYield')
$w = 'D:\PWWork\worktrees\w-renew'; $m = 'D:\PWWork\mahakaran'; Remove-Item "$m\tests.done", "$m\tests.log" -ErrorAction SilentlyContinue
while (Get-Process -Name 'UnrealEditor*', 'UnrealBuildTool', 'dotnet' -ErrorAction SilentlyContinue) { Start-Sleep -Milliseconds 400 }
$p = Start-Process 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' -PassThru -NoNewWindow -ArgumentList "`"$w\PerfectWorld.uproject`"", "-ExecCmds=`"Automation RunTests $Set;Quit`"", '-TestExit="Automation Test Queue Empty"', '-unattended', '-nullrhi', '-nosplash', '-nosound', "-abslog=$m\tests.log"
$null = $p.Handle; if (-not $p.WaitForExit(1500000)) { Stop-Process -Id $p.Id -Force }
Push-Location $w; git diff --quiet -- Config/DefaultEngine.ini; if ($LASTEXITCODE) { git restore -- Config/DefaultEngine.ini }; Pop-Location
"exit $($p.ExitCode) pass $((Select-String -Path $m\tests.log -Pattern 'Result=\{Success\}').Count) fail $((Select-String -Path $m\tests.log -Pattern 'Result=\{Fail').Count)" | Set-Content "$m\tests.done"
