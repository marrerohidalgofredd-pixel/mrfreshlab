@echo off
cd /d "%~dp0"
echo Comparando tres tramos historicos de 120 dias. La primera descarga puede tardar varios minutos.
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  py -3 comparar_periodos.py
) else (
  python comparar_periodos.py
)
if errorlevel 1 (
  echo.
  echo La prueba no se completo. Lee el error de arriba o vuelve a ejecutar este archivo.
  pause
  exit /b 1
)
start "" "%~dp0resultados_v05\informe_v05.html"
echo.
echo Informe y CSV guardados en la carpeta resultados_v05.
pause
