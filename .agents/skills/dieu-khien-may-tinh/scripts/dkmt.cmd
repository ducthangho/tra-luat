@echo off
rem One entry point for Windows: dkmt list_devices, dkmt call TOOL --device ALIAS --args-file F, dkmt host status
rem Runs the prebuilt programs of ..\bin from a private copy in %USERPROFILE%\.dkmt\bin. Never compiles.
rem DKMT_FROM_SOURCE=1 runs what build-rust.ps1 built instead.
setlocal EnableExtensions DisableDelayedExpansion
if not defined DKMT_SKILL_DIR for %%i in ("%~dp0..") do set "DKMT_SKILL_DIR=%%~fi"
set "EXE=dkmt-router.exe"
if /i "%~1"=="host" set "EXE=dkmt-hostd.exe"
set "DIR=%~dp0."
if "%DKMT_FROM_SOURCE%"=="1" goto run
set "SUMS=%~dp0..\bin\SHA256SUMS"
set "ID="
set "WHY=bin\SHA256SUMS is missing or damaged"
if exist "%SUMS%" for /f "usebackq tokens=1-2*" %%a in ("%SUMS%") do if "%%a %%b"=="# build" set "ID=%%c"
if not defined ID goto fallback
rem Exactly src- and 12 hex digits. A quote goes first: it would break the lines below.
set "ID=%ID:"=X%"
if not "%ID:~0,4%%ID:~16%"=="src-" goto fallback
if not "%ID:-=%"=="src%ID:~4%" goto fallback
if "%ID:~15%"=="" goto fallback
for /f "eol=a delims=-0123456789abcdef" %%x in ("%ID:~3%") do goto fallback
set "HOMEBIN=%USERPROFILE%\.dkmt\bin"
set "DIR=%HOMEBIN%\%ID%"
if exist "%DIR%\%EXE%" goto run
set "WHY=no prebuilt program for %PROCESSOR_ARCHITECTURE%"
if /i not "%PROCESSOR_ARCHITECTURE%"=="AMD64" if /i not "%PROCESSOR_ARCHITEW6432%"=="AMD64" goto fallback

rem Copied aside, checked there, then renamed: two first commands may run at the same time.
set "WHY=cannot write to %HOMEBIN%"
if not exist "%HOMEBIN%\" md "%HOMEBIN%" 2>nul
set /a TRY=0
:newtmp
set /a TRY+=1
if %TRY% gtr 20 goto fallback
set "STAGE=%DIR%.%RANDOM%%RANDOM%"
md "%STAGE%" 2>nul || goto newtmp
call :add dkmt-router.exe && call :add dkmt-hostd.exe || goto drop
set /a TRY=0
:rename
ren "%STAGE%" "%ID%" 2>nul && goto run
if exist "%DIR%\%EXE%" goto drop
set /a TRY+=1
set "WHY=cannot create %DIR%"
rem A virus scanner may still hold the new files.
if %TRY% leq 5 ping -n 2 127.0.0.1 >nul & goto rename
:drop
del /q "%STAGE%\*.exe" 2>nul
rd "%STAGE%" 2>nul
if exist "%DIR%\%EXE%" goto run

:fallback
if "%EXE%"=="dkmt-hostd.exe" >&2 echo dkmt: %WHY%; dkmt host needs the prebuilt program & exit /b 1
>&2 echo dkmt: %WHY%; using dc-router.py
set "PY=py -3"
python --version >nul 2>&1 && set "PY=python"
endlocal & setlocal DisableDelayedExpansion & set "DKMT_SKILL_DIR=%DKMT_SKILL_DIR%" & %PY% "%~dp0dc-router.py" %*
exit /b %ERRORLEVEL%

:run
rem The program must not inherit the variables of this file.
endlocal & setlocal DisableDelayedExpansion & set "DKMT_SKILL_DIR=%DKMT_SKILL_DIR%" & "%DIR%\%EXE%" %*
exit /b %ERRORLEVEL%

:add
set "WHY=bin\windows-x64\%1 does not match SHA256SUMS"
set "WANT="
set "GOT="
copy /b "%~dp0..\bin\windows-x64\%1" "%STAGE%\%1" >nul 2>&1 || exit /b 1
for /f "usebackq tokens=1,2" %%a in ("%SUMS%") do if "%%b"=="windows-x64/%1" set "WANT=%%a"
for /f "skip=1 delims=" %%h in ('certutil -hashfile "%STAGE%\%1" SHA256') do if not defined GOT set "GOT=%%h"
if not defined WANT exit /b 1
if /i not "%GOT: =%"=="%WANT%" exit /b 1
set "WHY=the prebuilt %1 does not run here"
"%STAGE%\%1" --version >nul 2>&1 || exit /b 1
exit /b 0
