@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  py -3 coordinador.py
) else (
  python coordinador.py
)
if errorlevel 1 (
  echo No se pudo actualizar. Revisa el mensaje anterior.
  pause
  exit /b 1
)
start "" "%~dp0oficina_departamentos.html"
