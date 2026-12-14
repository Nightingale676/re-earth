@echo off
call "%~dp0Unreal\Play.cmd" -FreshStart %*
if errorlevel 1 pause
