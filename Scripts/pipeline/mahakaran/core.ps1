$b='D:\b\mk4'; $w='D:\PWWork\worktrees\w-renew'; $l='D:\PWWork\mahakaran\core.log'; Remove-Item 'D:\PWWork\mahakaran\core.done' -ErrorAction SilentlyContinue
cmd /c "`"D:\VS\BuildTools\VC\Auxiliary\Build\vcvars64.bat`" >nul && D:\Tools\CMake\bin\cmake.exe -S $w -B $b -A x64 && D:\Tools\CMake\bin\cmake.exe --build $b --config Release --parallel 3 && cd /d $b && D:\Tools\CMake\bin\ctest.exe -C Release --output-on-failure" *> $l
"exit $LASTEXITCODE" | Set-Content 'D:\PWWork\mahakaran\core.done'
