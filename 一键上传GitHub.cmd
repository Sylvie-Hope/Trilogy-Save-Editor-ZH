@echo off
setlocal
pushd "%~dp0" || exit /b 1
powershell.exe -NoProfile -ExecutionPolicy Bypass -File ".\upload-github.ps1" %*
set "result=%errorlevel%"
popd
if not "%result%"=="0" echo Upload failed. See message above.
if "%~1"=="" pause
exit /b %result%
