@echo off
setlocal
cd /d "%~dp0.."
where python >nul 2>nul
if errorlevel 1 (
  echo Python was not found in PATH.
  echo Install Python 3, then run: python scripts\serve_review.py --open
  pause
  exit /b 1
)
python scripts\serve_review.py --open
if errorlevel 1 pause
