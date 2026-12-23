@echo off
setlocal EnableExtensions
cd /d "%~dp0"

where py >nul 2>nul
if errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo Python not found.
    pause
    exit /b 1
  )
)

if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv 2>nul
  if errorlevel 1 py -3 -m venv .venv 2>nul
  if errorlevel 1 py -m venv .venv 2>nul
  if errorlevel 1 python -m venv .venv 2>nul
)

if not exist ".venv\Scripts\python.exe" (
  echo Failed to create virtual environment.
  pause
  exit /b 1
)

".venv\Scripts\python.exe" -m pip install --upgrade pip setuptools wheel
".venv\Scripts\python.exe" -m pip install -r requirements.txt

echo.
echo Dependencies installed.
pause
