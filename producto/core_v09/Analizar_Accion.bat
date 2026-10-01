@echo off
cd /d "%~dp0"
echo Bot Analista de Acciones. Escribe un simbolo de Stooq, por ejemplo AAPL.US.
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  py -3 analista_acciones.py
) else (
  python analista_acciones.py
)
if errorlevel 1 (
  echo No se pudo completar la ficha. Puedes usar un CSV diario con --csv desde terminal.
)
pause
