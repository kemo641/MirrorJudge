@echo off
REM MirrorJudge Launcher for Windows
REM This script runs the MirrorJudge application

echo ============================================
echo   MirrorJudge - The Mystical Smart Mirror
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

REM Check if requirements are installed
python -c "import cv2" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    echo This may take a few minutes...
    echo.
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)

REM Run the application
echo Starting MirrorJudge...
echo.
python main.py

REM Pause if there was an error
if errorlevel 1 (
    echo.
    echo Application exited with an error.
    pause
)
