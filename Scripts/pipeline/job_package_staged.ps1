param([string]$Tag = "pkg")
# Resumable packaging for a host that powers off every 10-20 minutes. Each stage records "<stage> <sha>" in
# D:\PWWork\logs\<Tag>.stages when it succeeds, and a rerun skips stages already done for this commit:
#   build (game target) -> cook (iterative, so a killed cook keeps its progress) -> stage+pak+archive.
# Writes D:\PWWork\logs\<Tag>.done like job_package.ps1 when every stage has finished.
$env:TEMP = 'D:\PWTemp'; $env:TMP = 'D:\PWTemp'
Set-Location D:\Dev\PerfectWorld
$sha = (git rev-parse HEAD).Trim()
$stages = "D:\PWWork\logs\$Tag.stages"
$done = if (Test-Path $stages) { Get-Content $stages } else { @() }
$uat = 'D:\Epic Games\UE_5.8\Engine\Build\BatchFiles\RunUAT.bat'
$common = @('BuildCookRun', '-project=D:\Dev\PerfectWorld\PerfectWorld.uproject', '-noP4', '-unattended', '-utf8output',
            '-platform=Win64', '-clientconfig=Development', '-ubtargs=-NoUBA')
$plan = @(
    @{ Name = 'build'; Args = @('-build', '-skipcook') },
    @{ Name = 'cook';  Args = @('-skipbuild', '-cook', '-iterate') },
    @{ Name = 'stage'; Args = @('-skipbuild', '-skipcook', '-stage', '-pak', '-archive', '-archivedirectory=D:\PWBuilds') }
)
# A link killed mid-write leaves a preallocated exe whose tail is zeros; UBT then calls it up to date.
function Test-ExeWhole([string]$Path) {
    $f = Get-Item $Path -ErrorAction SilentlyContinue
    if (-not $f) { return $false }
    $s = [IO.File]::OpenRead($Path)
    try {
        $s.Seek(-4096, 'End') | Out-Null
        $b = New-Object byte[] 4096
        [void]$s.Read($b, 0, 4096)
        return (($b | Where-Object { $_ -ne 0 }).Count -gt 0)
    } finally { $s.Close() }
}
$gameExe = 'D:\Dev\PerfectWorld\Binaries\Win64\PerfectWorld.exe'
$code = 0
foreach ($step in $plan) {
    if ($done -contains "$($step.Name) $sha") { continue }
    if ($step.Name -eq 'build' -and (Test-Path $gameExe) -and -not (Test-ExeWhole $gameExe)) {
        Remove-Item $gameExe, 'D:\Dev\PerfectWorld\Binaries\Win64\PerfectWorld.pdb' -Force -ErrorAction SilentlyContinue
    }
    & $uat @common @($step.Args) *> "D:\PWWork\logs\$Tag.$($step.Name).txt"
    $code = $LASTEXITCODE
    if ($code -ne 0) { break }
    if ($step.Name -eq 'build' -and -not (Test-ExeWhole $gameExe)) { $code = 99; break }
    Add-Content $stages "$($step.Name) $sha"
}
$pe = Get-Item D:\PWBuilds\Windows\PerfectWorld\Binaries\Win64\PerfectWorld.exe -ErrorAction SilentlyContinue
$size = if ($pe) { $pe.Length } else { 0 }
Set-Content "D:\PWWork\logs\$Tag.done" "exit $code sha $sha exe $size"
