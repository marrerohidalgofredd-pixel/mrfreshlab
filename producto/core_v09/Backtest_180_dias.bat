@echo off
cd /d "%~dp0"
echo Cargando 180 dias antiguos de BTC/USDT. Esto puede tardar un poco...
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  py -3 app.py --source backtest --days 180 --end-date 2026-08-30 --port 8767
) else (
  python app.py --source backtest --days 180 --end-date 2026-08-30 --port 8767
)
echo.
echo La ventana se ha detenido. Revisa el mensaje de arriba si hubo un error.
pause
