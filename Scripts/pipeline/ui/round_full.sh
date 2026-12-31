cd /d/PWWork/ui_design/build
F="PerfectWorld.TitleR5+PerfectWorld.TitleView+PerfectWorld.CreationPause+PerfectWorld.JournalPanel+PerfectWorld.KeyBindingsPanel+PerfectWorld.QuestPanel+PerfectWorld.AttributeRadar+PerfectWorld.Phase2+PerfectWorld.P313+PerfectWorld.P35+PerfectWorld.StartAcknowledgement+PerfectWorld.CommerceUi+PerfectWorld.Minimap+PerfectWorld.Acceptance+PerfectWorld.AwakeningFloor+PerfectWorld.Examination"
bash round.sh $1 ${2:-1920x1080,1280x720,1280x720@1.5} "$F" > round$1.txt 2>&1; echo done >> round$1.txt
