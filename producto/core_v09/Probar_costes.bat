@echo off
cd /d "%~dp0"
echo Comparando seis tramos y tres escenarios de costes virtuales...
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  py -3 probar_costes.py
) else (
  python probar_costes.py
)
if errorlevel 1 (
  echo.
  echo La prueba no se completo. Lee el error de arriba.
  pause
  exit /b 1
)
start "" "%~dp0resultados_v07\informe_v07.html"
echo Informe y CSV guardados en resultados_v07.
pause
