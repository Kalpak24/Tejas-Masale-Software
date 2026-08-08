@echo off
title Tejas Masala ERP Launcher
cd /d "%~dp0"

echo Checking for existing processes on port 8000...
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8000 ^| findstr LISTENING') do (
    echo Port 8000 is currently in use by process ID %%a.
    echo Terminating old process to free up the port...
    taskkill /f /pid %%a
)

echo.
echo Starting Tejas Masala ERP System...
echo.

python main.py

if %ERRORLEVEL% neq 0 (
    echo.
    echo [ERROR] Application failed to start or exited with an error.
    pause
)
