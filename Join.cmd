@echo off
setlocal
set /p "ADDRESS=Host IPv4 address: "
powershell.exe -NoProfile -Command "if ($env:ADDRESS -notmatch '^([0-9]{1,3}\.){3}[0-9]{1,3}$' -or -not [ipaddress]::TryParse($env:ADDRESS,[ref]$null)) {exit 1}"
if errorlevel 1 (echo Invalid IPv4 address & pause & exit /b 1)
call "%~dp0Launch.cmd" %ADDRESS%
