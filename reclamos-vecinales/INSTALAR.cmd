@echo off
cd /d "%~dp0"
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt -r backend\requirements.txt
if errorlevel 1 goto error
pushd web
call npm.cmd ci
if errorlevel 1 goto error
call npm.cmd run build
if errorlevel 1 goto error
popd
.venv\Scripts\python.exe scripts\prepare_model.py
if errorlevel 1 goto error
echo Instalacion completa. Abre INICIAR.cmd.
pause
exit /b 0
:error
echo No se completo la instalacion. Revisa los mensajes anteriores.
pause
exit /b 1
