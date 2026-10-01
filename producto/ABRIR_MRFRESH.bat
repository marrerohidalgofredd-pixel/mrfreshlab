@echo off
setlocal
cd /d "%~dp0"
set "PY=python"
where py >nul 2>nul
if not errorlevel 1 set "PY=py -3"
%PY% --version >nul 2>nul
if errorlevel 1 (
  echo Python 3.10 o superior requerido.
  pause
  exit /b 1
)
%PY% -X utf8 iniciar.py --open
if errorlevel 1 pause
