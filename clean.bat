@echo off
setlocal
cd /d "%~dp0"

if exist build rd /s /q build
if exist dist rd /s /q dist
if exist .pytest_cache rd /s /q .pytest_cache
for /d %%D in (__pycache__) do rd /s /q "%%D" 2>nul
del /q *.spec 2>nul

echo Clean complete.
pause
