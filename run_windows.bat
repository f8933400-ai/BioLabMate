@echo off
setlocal

cd /d "%~dp0"

set "PYTHON=%~dp0.venv\Scripts\python.exe"

if not exist "%PYTHON%" (
    echo BioLabMate virtual environment was not found.
    echo Please install dependencies first:
    echo   python -m venv .venv
    echo   .venv\Scripts\activate
    echo   python -m pip install --upgrade pip
    echo   python -m pip install -r requirements.txt -c constraints.txt
    echo.
    pause
    exit /b 1
)

echo Starting BioLabMate...
"%PYTHON%" app.py

echo.
echo BioLabMate has closed.
pause
