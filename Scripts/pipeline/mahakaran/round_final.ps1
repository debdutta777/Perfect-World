# last bake, pictures, every scripted walk, the frame times, the game's own tests
$m='D:\PWWork\mahakaran'; $o='D:\PWWork\results\mahakaran\step5_place\walks'; Remove-Item "$m\s5\final.done" -EA SilentlyContinue
while (-not (Test-Path "$m\walk_round.done")) { Start-Sleep 3 }
& "$m\s5\go.ps1" -Steps 'surfaces,meshes,level' -Cams 'n1_,n2_,n4_,n6_,n7_,n9_,n13,1_across,m2,5_,6_,7_'
if ((Get-Content "$m\chain.done") -match 'stopped') { 'bake stopped' | Set-Content "$m\s5\final.done"; exit 1 }
foreach ($p in 'perf','round','tour','tank','jumps','pushes','locked') { & "$m\walk.ps1" -Part $p -Out $o }
& "$m\tests.ps1"
'all run' | Set-Content "$m\s5\final.done"

