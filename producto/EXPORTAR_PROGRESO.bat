@echo off
setlocal
cd /d "%~dp0"
set "PY=python"
where py >nul 2>nul
if not errorlevel 1 set "PY=py -3"
%PY% -X utf8 respaldo.py --release
if errorlevel 1 (
  echo No se pudo crear el paquete. Revisa el error anterior.
) else (
  echo ZIP completo guardado en la carpeta dist.
)
pause
