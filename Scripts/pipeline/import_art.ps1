param(
    [string]$Family = '',             # comma list, such as "northfacade,facade"; empty means every family that has FBX files
    [string]$Stage = 'all',           # all, dry, surfaces, meshes, verify, level (comma list)
    [switch]$Force,                   # make finished assets again
    [switch]$AllSurfaces,             # every surface of every table; the default is those in use and all of the game's own boxes
    [switch]$KeepLevel,               # photograph the test level as it is
    [switch]$ShowWindow,              # a visible editor for the pictures, if the off-screen one gives none
    [string]$Scene = '',              # 'review': the bridge, the river bank, vehicles and street goods from 2 m (pw_review.py)
    [string]$Only = '',               # comma list of cameras
    [string]$Looks = '',              # JSON file with light settings to try, see pw_test_level.py
    [int]$Big = 1,                    # 2 takes the pictures at 3840 x 2160
    [switch]$Wait,                    # wait for another Unreal to end instead of giving up
    [int]$MaxMinutes = 180,           # for one Unreal process
    [string]$Tex = '', [string]$Fbx = '', [string]$Shots = ''
)
# Brings the Blender kit into Unreal: dry run, then surfaces, then one process for each family, then the test level and its pictures.
# Safe to stop and to start again: finished assets are skipped. Everything it makes is under Content\PW, Content\_Staging and Saved,
# which git ignores. Exit code: 0 good, 1 problems (listed), 2 a process died, 3 another Unreal is running.
. "$PSScriptRoot\paths.ps1"
$art = "$($pw.project)\Tools\Art"
$scripts = "$art\unreal"
if (-not $Tex) { $Tex = "$($pw.workRoot)\artlab\tex" }
if (-not $Fbx) { $Fbx = "$($pw.workRoot)\artlab\fbx" }
if (-not $Shots) { $Shots = "$($pw.workRoot)\artlab\view\unreal" }
$editor = "$($pw.engineRoot)\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$project = "$($pw.project)\PerfectWorld.uproject"
$stages = if ($Stage -eq 'all') { 'dry', 'surfaces', 'meshes', 'level' } else { $Stage.Split(',') | ForEach-Object { $_.Trim() } }
$unknown = @($stages | Where-Object { $_ -notin 'dry', 'surfaces', 'meshes', 'verify', 'level' })
if ($unknown) { Write-Output "unknown stage: $unknown"; exit 1 }
$script:worst = 0

function Read-Report([string]$Path) {
    if (Test-Path $Path) { Get-Content -Raw -Encoding UTF8 $Path | ConvertFrom-Json } else { $null }
}

# Starts one Unreal process, waits for it and returns its report, or null if it died before writing one.
function Invoke-Unreal([string]$Name, [string]$Arguments, [hashtable]$Settings) {
    $report = "$logs\art_$Name.json"
    for ($try = 1; $try -le 3; $try++) {
        Remove-Item $report -ErrorAction SilentlyContinue
        $env:PW_ART = $art; $env:PW_TEX = $Tex; $env:PW_FBX = $Fbx; $env:PW_REPORT = $report
        $env:PW_FORCE = if ($Force -and $try -eq 1) { '1' } else { '0' }  # a second try goes on where the first one stopped
        foreach ($key in $Settings.Keys) { Set-Item "env:$key" $Settings[$key] }
        $log = "$logs\art_$Name.log"
        Write-Output "START $Name, try $try, $(Get-Date -Format HH:mm:ss), log $log" | Out-Host
        $p = Start-Process -FilePath $editor -ArgumentList "`"$project`" $Arguments -unattended -nosplash -nosound -EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities -abslog=`"$log`"" -NoNewWindow -PassThru
        $null = $p.Handle  # keeps the exit code readable
        [long]$peak = 0
        $end = (Get-Date).AddMinutes($MaxMinutes)
        while (-not $p.WaitForExit(5000)) {
            $p.Refresh()
            if (-not $p.HasExited) { $peak = [Math]::Max([long]$peak, [long]$p.PeakPagedMemorySize64) }
            if ((Get-Date) -gt $end) { Write-Output "$Name ran over $MaxMinutes minutes and was stopped" | Out-Host; Stop-Process -Id $p.Id -Force; $p.WaitForExit(); break }
        }
        Write-Output "END $Name, exit $($p.ExitCode), $(Get-Date -Format HH:mm:ss), peak memory $([Math]::Round($peak / 1GB, 1)) GB (shader workers not counted)" | Out-Host
        $read = Read-Report $report
        if ($read) { return $read }
        if (Test-Path $log) { Select-String -Path $log -Pattern 'PWART .*FAIL|Fatal error|Out of memory' | Select-Object -Last 3 | ForEach-Object { $_.Line } | Out-Host }
        if ((Test-Path $log) -and (Select-String -Quiet -Path $log -Pattern 'PWART .*_FAIL')) { break }  # our own script raised: a second try would raise again
    }
    $null
}

function Show-Result([string]$Name, $Report) {
    if (-not $Report) { Write-Output "RESULT $Name DIED: no report was written"; $script:worst = 2; return }
    if ($Report.failed) {  # our own script raised: the process did not crash, and the same run would raise again
        Write-Output "RESULT $Name FAILED: the script stopped with an error"
        $Report.error -split "`n" | Where-Object { $_.Trim() } | Select-Object -Last 8 | ForEach-Object { Write-Output "  $_" }
        if ($script:worst -lt 1) { $script:worst = 1 }
        return
    }
    $count = @($Report.problems).Count
    Write-Output "RESULT $Name $(if ($count) { 'BAD' } else { 'OK' }): $count problems, $($Report.seconds) s"
    $Report.problems | Select-Object -First 25 | ForEach-Object { Write-Output "  PROBLEM $_" }
    if ($count -and $script:worst -lt 1) { $script:worst = 1 }
}

# ---- without Unreal
$dry = "$logs\art_dry.json"
Remove-Item $dry -ErrorAction SilentlyContinue
$ask = @("$scripts\check_kit.py", '--art', $art, '--tex', $Tex, '--fbx', $Fbx, '--report', $dry)
if ($Family) { $ask += '--family', $Family }
python @ask
$checked = Read-Report $dry
if (-not $checked) { Write-Output 'RESULT dry run failed'; exit 1 }
python "$scripts\pw_scene.py" --art $art --fbx $Fbx
$sceneGood = $LASTEXITCODE -eq 0
python "$scripts\check_shaders.py" "$($pw.tempRoot)\art_shaders"
$shadersGood = $LASTEXITCODE -eq 0
if (-not ($sceneGood -and $shadersGood) -or $checked.other_problems) { Write-Output 'RESULT dry run BAD: nothing was imported'; exit 1 }
$bad = @($checked.bad_families)
$families = @($checked.families | Where-Object { $_ -notin $bad })
if ($bad) { Write-Output "RESULT these families have problems and are left out: $($bad -join ', ')"; $script:worst = 1 }
if (-not ($stages | Where-Object { $_ -ne 'dry' })) { exit $script:worst }
if (-not $families) { Write-Output 'RESULT no family is left to import'; exit 1 }

# ---- Unreal, one process at a time
$hold = "$($pw.workRoot)\hold_editor_tests.txt"
while ((Test-Path $hold) -and ((Get-Date) - (Get-Item $hold).LastWriteTime).TotalMinutes -lt 50) { Start-Sleep 10 }
function Find-OtherUnreal { @(Get-CimInstance Win32_Process | Where-Object { $_.Name -like 'UnrealEditor*' -or $_.Name -eq 'UnrealBuildTool.exe' -or ($_.Name -eq 'dotnet.exe' -and $_.CommandLine -match 'UnrealBuildTool') }) }  # Build.bat runs the build tool as "dotnet UnrealBuildTool.dll"
while ($Wait -and (Find-OtherUnreal)) { Start-Sleep 5 }
$other = Find-OtherUnreal
if ($other) { Write-Output "RESULT another Unreal is running ($($other.Name -join ', ')); start this again when it has ended"; exit 3 }
$list = $families -join ','
$bake = "-run=pythonscript -script=`"$($scripts.Replace('\', '/'))/bake_kit.py`""
$go = $true
if ('surfaces' -in $stages) {  # needs a renderer, or the materials are not compiled and errors stay hidden
    $r = Invoke-Unreal 'surfaces' "$bake -AllowCommandletRendering" @{ PW_STAGE = 'surfaces'; PW_FAMILY = $list; PW_SURFACES = $(if ($AllSurfaces) { 'all' } else { '' }) }
    Show-Result 'surfaces' $r
    $go = $r -and -not $r.failed
}
if ($go -and ('meshes' -in $stages -or 'verify' -in $stages)) {
    $what = if ('meshes' -in $stages) { 'meshes,verify' } else { 'verify' }
    foreach ($name in $families) {
        # Not a commandlet: Unreal's mesh subsystem, which makes the LODs of see-through pieces, only exists in the full editor.
        $r = Invoke-Unreal "mesh_$name" "-ExecutePythonScript=`"$($scripts.Replace('\', '/'))/bake_kit.py`" -nullrhi" @{ PW_STAGE = $what; PW_FAMILY = $name }
        Show-Result $name $r
        if (-not $r -or $r.failed) { $go = $false; break }
    }
}
if ($go -and 'level' -in $stages) {
    $screen = if ($ShowWindow) { '' } else { '-RenderOffscreen' }
    $screen += ' -ini:EditorSettings:[/Script/UnrealEd.EditorPerformanceSettings]:bDisableRealtimeViewportsInRemoteSessions=False,[/Script/UnrealEd.EditorPerformanceSettings]:bThrottleCPUWhenNotForeground=False'
    $r = Invoke-Unreal 'level' "-ExecutePythonScript=`"$($scripts.Replace('\', '/'))/pw_test_level.py`" $screen" @{ PW_SHOTS = $Shots; PW_LEVEL = $(if ($KeepLevel) { 'keep' } else { 'build' }); PW_SCENE = $Scene; PW_CAMERAS = $Only; PW_LOOKS = $Looks; PW_BIG = $Big }
    Show-Result 'level' $r
    if ($r) { $r.pictures | ForEach-Object { Write-Output "  PICTURE $_" } }
}
$size = { param($p) if (Test-Path $p) { [Math]::Round((Get-ChildItem $p -Recurse -File | Measure-Object Length -Sum).Sum / 1GB, 2) } else { 0 } }
Write-Output "RESULT finished with exit $script:worst; Content\PW is $(& $size "$($pw.project)\Content\PW") GB"
exit $script:worst
