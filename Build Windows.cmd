@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Unreal\Package-Windows.ps1" %*
if errorlevel 1 pause
