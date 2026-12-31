param([string]$Script,[string]$Name='py',[string]$Extra='',[switch]$Render)
# One Unreal python step of step 8, waits for others. Log s8\<name>.log
$w='D:\PWWork\worktrees\w-renew';$m='D:\PWWork\mahakaran\s8';Set-Location $w;Remove-Item "$m\$Name.done","$m\$Name.log" -ErrorAction SilentlyContinue
while (Get-Process -Name 'UnrealEditor*','UnrealBuildTool','dotnet','PerfectWorld*' -ErrorAction SilentlyContinue){Start-Sleep -Milliseconds 500}
foreach($e in $Extra.Split(';')){if($e){$k,$v=$e.Split('=',2);Set-Item "env:$k" $v}}
$c="`"$w\PerfectWorld.uproject`"",'-unattended','-nosplash','-nosound','-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities,MetaHumanCharacter',"-abslog=$m\$Name.log",'-run=pythonscript',"-script=$($Script -replace '\\','/')",'-AllowCommandletRendering'
$p=Start-Process 'D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' -ArgumentList $c -NoNewWindow -PassThru -Wait
git diff --quiet -- Config/DefaultEngine.ini;if($LASTEXITCODE){git restore -- Config/DefaultEngine.ini}
"exit $($p.ExitCode)"|Set-Content "$m\$Name.done"
