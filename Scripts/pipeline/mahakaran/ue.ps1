param([string]$What, [string]$Extra = '')
# One Unreal step for the Mahakaran level in w-renew: surfaces, meshes, level. Waits until no other Unreal or build runs. Log: D:\PWWork\mahakaran\ue_<what>.log
$w = 'D:\PWWork\worktrees\w-renew'; $m = 'D:\PWWork\mahakaran'; $ue = 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
Set-Location $w
$log = "$m\ue_$What.log"; Remove-Item $log, "$m\ue_$What.done", "$m\ue_$What.json" -ErrorAction SilentlyContinue
while (Get-Process -Name 'UnrealEditor*', 'UnrealBuildTool', 'dotnet', 'PerfectWorld*' -ErrorAction SilentlyContinue) { Start-Sleep -Milliseconds 400 }
$env:PW_ART = "$w\Tools\Art"; $env:PW_TEX = 'D:\PWWork\artlab\tex'; $env:PW_FBX = 'D:\PWWork\artlab\fbx'; $env:PW_REPORT = "$m\ue_$What.json"
$env:PW_FORCE = '0'; $env:PW_FAMILY = 'mahakaran,renewtrees'; $env:PW_SURFACES = ''; $env:PW_SHOTS = 'D:/PWWork/results/mahakaran'
foreach ($e in $Extra.Split(';')) { if ($e) { $k, $v = $e.Split('=', 2); Set-Item "env:$k" $v } }
$s = "$w/Tools/Art/unreal" -replace '\\', '/'
$c = "`"$w\PerfectWorld.uproject`"", '-unattended', '-nosplash', '-nosound', '-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities', "-abslog=$log", '-ini:EditorSettings:[/Script/UnrealEd.EditorPerformanceSettings]:bDisableRealtimeViewportsInRemoteSessions=False'
$env:PW_QUADS = 'D:/PWWork/mahakaran/fxquads'
switch ($What) {
  'fx' { if (-not $env:PW_FX_STAGE) { $env:PW_FX_STAGE = 'particles,relief' }; $c += '-run=pythonscript', "-script=$s/mahakaran_fx.py", '-AllowCommandletRendering' }
  'surfaces' { $env:PW_STAGE = 'surfaces'; $c += '-run=pythonscript', "-script=$s/bake_kit.py", '-AllowCommandletRendering' }
  'meshes' { $env:PW_STAGE = 'meshes,verify'; $c += "-ExecutePythonScript=$s/bake_kit.py", '-nullrhi' }
  { $_ -in 'level', 'dusk' } { if ($What -eq 'dusk') { $env:PW_HOUR = 'dusk' };  $c += "-ExecutePythonScript=$s/mahakaran_level.py", '-RenderOffscreen' }
}
$t = Get-Date
$p = Start-Process $ue -ArgumentList $c -NoNewWindow -PassThru -Wait
$d = git diff -U0 -- Config/DefaultEngine.ini | ? { $_ -match '^[+-][^+-]' }
if ($d) { git restore -- Config/DefaultEngine.ini }
"exit $($p.ExitCode) seconds $([int]((Get-Date) - $t).TotalSeconds) ini_restored $([bool]$d)" | Set-Content "$m\ue_$What.done"
