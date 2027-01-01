@echo off
setlocal
title Visit a school of 2042
set "SCHOOL=%~1"
if not "%SCHOOL%"=="" goto start
echo.
echo   Which school do you want to visit?
echo.
echo   1  Lalkuthi Government School   a round garden tower of warm wood and brick, free places for all
echo   2  Rajhansa House               white wings over a lake at the end of a long avenue, the school of rich families
echo.
echo   The campuses of the other ten schools are not built yet.
echo.
choice /c 12 /n /m "  Press 1 or 2: "
if errorlevel 255 goto end
if errorlevel 2 (set "SCHOOL=rajhansa") else (set "SCHOOL=lalkuthi")
:start
if /i not "%SCHOOL%"=="lalkuthi" if /i not "%SCHOOL%"=="rajhansa" (
  echo   The campus of "%SCHOOL%" is not built yet. Choose lalkuthi or rajhansa.
  goto end
)
powershell -NoProfile -ExecutionPolicy Bypass -File "D:\PWWork\worktrees\w-school\Scripts\pipeline\schools\campus\play.ps1" -School %SCHOOL% %2 %3 %4 %5 %6 %7 %8 %9
:end
pause
