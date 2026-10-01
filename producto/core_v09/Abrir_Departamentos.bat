@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  py -3 oficina_departamentos.py
) else (
  python oficina_departamentos.py
)
if errorlevel 1 (
  echo No se pudo abrir la oficina. Revisa el mensaje anterior.
  pause
)
