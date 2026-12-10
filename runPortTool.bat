@echo off
setlocal

set "PYTHON=%~dp0.venv\Scripts\python.exe"

REM Check that the venv python exists
if not exist "%PYTHON%" (
    echo [ERROR] Virtual env not found. Run first: python -m venv .venv
    pause
    exit /b 1
)

REM Check psutil, install if missing
"%PYTHON%" -c "import psutil" >nul 2>&1
if errorlevel 1 (
    echo Installing required package: psutil ...
    "%PYTHON%" -m pip install psutil
    if errorlevel 1 (
        echo [ERROR] Failed to install psutil. Run manually:
        echo    "%PYTHON%" -m pip install psutil
        pause
        exit /b 1
    )
)

REM Launch the app windowless (pythonw = no console window), do not wait for it
start "" "%~dp0.venv\Scripts\pythonw.exe" "%~dp0main.py"
endlocal
exit /b 0
