@echo off
rem Opens the new title and New Life screens from the test copy (w-ui), in a window, with its own save folder.
rem Extra words after the file name are handed to the game; the start-up test uses that.
setlocal
title Perfect World - new menu test
set "W=D:\PWWork\worktrees\w-ui"
set "UE=D:\TOOLS\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
set "SUFFIX=play_new_menu"
set "LOG=D:\PWWork\ui_design\play_new_menu.log"
set "EXTRA=%*"

echo.
echo   PERFECT WORLD: AWAKENING - test of the new menu
echo   ------------------------------------------------
echo.

if not exist "%UE%" (
  echo   Unreal was not found here:
  echo   %UE%
  goto stop
)
if not exist "%W%\PerfectWorld.uproject" (
  echo   The test copy of the game was not found here:
  echo   %W%
  goto stop
)
if not exist "%W%\Binaries\Win64\UnrealEditor-PerfectWorld.dll" (
  echo   The game is not built yet, so it cannot start.
  echo   Ask for a build of the new menu, then try again.
  goto stop
)

:check
set "BUSY="
for %%P in (UnrealEditor.exe UnrealEditor-Cmd.exe UnrealBuildTool.exe UnrealPak.exe dotnet.exe) do (
  "%SystemRoot%\System32\tasklist.exe" /nh /fi "IMAGENAME eq %%P" 2>nul | "%SystemRoot%\System32\find.exe" /i "%%P" >nul && set "BUSY=%%P"
)
if not defined BUSY goto play
echo   Another Unreal program is running now: %BUSY%
echo   This PC can only run one at a time. Nothing was started or closed.
echo.
if defined EXTRA exit /b 2
"%SystemRoot%\System32\choice.exe" /c WC /n /m "  Press W to wait and start by itself, or C to close this window: "
if errorlevel 2 exit /b 2
echo   Waiting. The game opens when the other one has finished.
:wait
"%SystemRoot%\System32\timeout.exe" /t 5 /nobreak >nul
set "BUSY="
for %%P in (UnrealEditor.exe UnrealEditor-Cmd.exe UnrealBuildTool.exe UnrealPak.exe dotnet.exe) do (
  "%SystemRoot%\System32\tasklist.exe" /nh /fi "IMAGENAME eq %%P" 2>nul | "%SystemRoot%\System32\find.exe" /i "%%P" >nul && set "BUSY=%%P"
)
if defined BUSY goto wait

:play
echo   Starting. The title screen takes about half a minute to appear.
echo   Your other saves are not used: this test keeps its own in
echo   %W%\Saved_%SUFFIX%
echo.
echo   Leave this window open. It closes when you quit the game.
start "" /wait "%UE%" "%W%\PerfectWorld.uproject" -game -windowed -ResX=1600 -ResY=900 -nosplash -saveddirsuffix=%SUFFIX% "-abslog=%LOG%" %EXTRA%
set "CODE=%ERRORLEVEL%"
if "%CODE%"=="0" exit /b 0
echo.
echo   The game stopped with an error (code %CODE%).
echo   What happened is written in %LOG%
if defined EXTRA exit /b %CODE%

:stop
if defined EXTRA exit /b 1
echo.
pause
exit /b 1
