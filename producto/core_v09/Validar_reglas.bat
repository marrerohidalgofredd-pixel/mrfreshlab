@echo off
cd /d "%~dp0"
echo Validando dos reglas en datos historicos separados. La primera descarga puede tardar varios minutos.
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  py -3 validar_reglas.py
) else (
  python validar_reglas.py
)
if errorlevel 1 (
  echo.
  echo La prueba no se completo. Lee el error de arriba y vuelve a intentarlo.
  pause
  exit /b 1
)
start "" "%~dp0resultados_v06\informe_v06.html"
echo Informe y CSV guardados en resultados_v06.
pause
