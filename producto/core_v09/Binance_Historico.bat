@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  py -3 app.py --source binance
) else (
  python app.py --source binance
)
echo.
echo La ventana se ha detenido. Revisa el mensaje de arriba si hubo un error.
pause
