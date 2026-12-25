# Restores the Visual Studio Build Tools that lived on D:, using the installer and instance record that survived on C:.
$sw = [Diagnostics.Stopwatch]::StartNew()
$p = Start-Process 'C:\Program Files (x86)\Microsoft Visual Studio\Installer\setup.exe' -PassThru -Wait -ArgumentList 'repair', '--installPath', 'D:\VS\BuildTools', '--passive', '--norestart', '--nocache'
Set-Content D:\PWWork\logs\vs_repair.done "exit $($p.ExitCode) seconds $([int]$sw.Elapsed.TotalSeconds)"
Get-Content D:\PWWork\logs\vs_repair.done
Get-ChildItem 'D:\VS\BuildTools\VC\Tools\MSVC' -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Name
