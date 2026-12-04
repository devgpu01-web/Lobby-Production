@echo off
title Lobby - Build installer
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python is not installed. Install Python 3.12 from python.org and tick "Add python.exe to PATH".
  pause & exit /b 1
)
py -3 build_windows.py
if errorlevel 1 (
  echo.
  echo BUILD FAILED. Read the message above, fix it, then double-click BUILD.bat again.
  pause & exit /b 1
)
echo.
echo DONE. Your installer is in the output folder.
pause
