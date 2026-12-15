@echo off
setlocal
pushd "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python instalar.py --demo
) else (
  py -3 instalar.py --demo
)
if errorlevel 1 (
  echo Confira os avisos acima. Consulte o README.md para instalar o Python.
) else (
  echo Abra a pasta saidas para ver a demonstracao.
  start "" explorer.exe "%CD%\saidas"
)
popd
pause
