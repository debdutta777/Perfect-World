param([string]$N='6')
$m='D:\PWWork\home'; Remove-Item "$m\chain6.done" -ErrorAction SilentlyContinue
& "$m\chain2.ps1" -N $N -Tests 'PerfectWorld.Home+PerfectWorld.CareHome+PerfectWorld.Doors+PerfectWorld.DoorBell+PerfectWorld.KitDoors+PerfectWorld.Furniture+PerfectWorld.ShopFurniture+PerfectWorld.InteriorKit+PerfectWorld.Art+PerfectWorld.Sky+PerfectWorld.Acceptance+PerfectWorld.LaneEnds+PerfectWorld.LaneStair+PerfectWorld.LaneLife+PerfectWorld.Persistence+PerfectWorld.Neighbourhood+PerfectWorld.City'
if ((Get-Content "$m\b$N.done") -eq 'exit 0') { & "$m\look.ps1" -Log "origins$N" -Step "origins$N" -Scenario 'origins_seating_cameras' }
'done' | Set-Content "$m\chain6.done"
