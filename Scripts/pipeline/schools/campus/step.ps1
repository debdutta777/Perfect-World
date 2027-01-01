# One Unreal step for the campus level in w-school: surfaces, meshes, level. Waits politely. Logs and done files: D:\PWWork\schools\campus\ue_<what>.*
param([string]$What, [string]$Extra = '')
$w = 'D:\PWWork\worktrees\w-school'; $m = 'D:\PWWork\schools\campus'; $ue = 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
Set-Location $w
$log = "$m\ue_$What.log"; Remove-Item $log, "$m\ue_$What.done", "$m\ue_$What.json" -ErrorAction SilentlyContinue
& "$w\Scripts\pipeline\home\busy.ps1"
$env:PW_ART = "$w\Tools\Art"; $env:PW_TEX = 'D:\PWWork\artlab\tex'; $env:PW_FBX = 'D:\PWWork\artlab\fbx'; $env:PW_REPORT = "$m\ue_$What.json"
$env:PW_FORCE = '0'; $env:PW_FAMILY = 'campus'; $env:PW_SURFACES = ''; $env:PW_SHOTS = 'D:/PWWork/results/schools/lalkuthi'
foreach ($e in $Extra.Split(';')) { if ($e) { $k, $v = $e.Split('=', 2); Set-Item "env:$k" $v } }
$s = "$w/Tools/Art/unreal" -replace '\\', '/'
$c = "`"$w\PerfectWorld.uproject`"", '-unattended', '-nosplash', '-nosound', '-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities', "-abslog=$log", '-ini:EditorSettings:[/Script/UnrealEd.EditorPerformanceSettings]:bDisableRealtimeViewportsInRemoteSessions=False'
switch ($What) {
  'surfaces' { $env:PW_STAGE = 'surfaces'; $c += '-run=pythonscript', "-script=$s/bake_kit.py", '-AllowCommandletRendering' }
  'meshes' { $env:PW_STAGE = 'meshes,verify'; $c += "-ExecutePythonScript=$s/bake_kit.py", '-nullrhi' }
  'level' { $c += "-ExecutePythonScript=$s/lalkuthi_level.py", '-RenderOffscreen' }
}
$map = "$w\Content\_Staging\Schools\L_Lalkuthi.umap"   # the editor cannot replace a level it knows of; the last good one is kept beside the logs
if ($What -eq 'level' -and $env:PW_LEVEL -ne 'keep' -and (Test-Path $map)) { Move-Item $map "$m\L_Lalkuthi.last.umap" -Force }
$t = Get-Date
$p = Start-Process $ue -ArgumentList $c -NoNewWindow -PassThru -Wait
Get-Date | Set-Content 'D:\PWWork\home\last_run.txt'
$d = git diff -U0 -- Config/DefaultEngine.ini | ? { $_ -match '^[+-][^+-]' }
$other = $d | ? { $_ -notmatch 'AndroidFileServer|^\+(bEnable|bAllow|bInclude|bUse|Security|Connection|External|Manual)|^\+$' }
if ($d -and -not $other) { git restore -- Config/DefaultEngine.ini }
"exit $($p.ExitCode) seconds $([int]((Get-Date) - $t).TotalSeconds) ini_restored $([bool]$d)" | Set-Content "$m\ue_$What.done"
