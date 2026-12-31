param([string]$What, [string]$Family = 'home,homeroom,shop,facade', [string]$Extra = '')
# One Unreal art step for w-home: ue.ps1 surfaces | meshes. Log: D:\PWWork\home\ue_<what>.log
$w = 'D:\PWWork\worktrees\w-home'; $m = 'D:\PWWork\home'; $ue = 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
Set-Location $w
$log = "$m\ue_$What.log"; Remove-Item $log, "$m\ue_$What.done", "$m\ue_$What.json" -ErrorAction SilentlyContinue
& "$m\busy.ps1"
$env:PW_ART = "$w\Tools\Art"; $env:PW_TEX = 'D:\PWWork\artlab\tex'; $env:PW_FBX = 'D:\PWWork\artlab\fbx'; $env:PW_REPORT = "$m\ue_$What.json"
$env:PW_FORCE = '0'; $env:PW_FAMILY = $Family; $env:PW_SURFACES = ''
foreach ($e in $Extra.Split(';')) { if ($e) { $k, $v = $e.Split('=', 2); Set-Item "env:$k" $v } }
$s = "$w/Tools/Art/unreal" -replace '\\', '/'
$c = "`"$w\PerfectWorld.uproject`"", '-unattended', '-nosplash', '-nosound', '-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities', "-abslog=$log"
if ($What -like 'surfaces*') { $env:PW_STAGE = 'surfaces'; $c += '-run=pythonscript', "-script=$s/bake_kit.py", '-AllowCommandletRendering' }
else { $env:PW_STAGE = 'meshes,verify'; $c += "-ExecutePythonScript=$s/bake_kit.py", '-nullrhi' }
$t = Get-Date
$p = Start-Process $ue -ArgumentList $c -NoNewWindow -PassThru -Wait
Get-Date | Set-Content "$m\last_run.txt"
$d = git diff -U0 -- Config/DefaultEngine.ini | ? { $_ -match '^[+-][^+-]' }
if ($d) { git restore -- Config/DefaultEngine.ini }
"exit $($p.ExitCode) seconds $([int]((Get-Date) - $t).TotalSeconds) ini_restored $([bool]$d)" | Set-Content "$m\ue_$What.done"
