@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Primero ejecuta INSTALAR.cmd.
  pause
  exit /b 1
)
.venv\Scripts\python.exe -m streamlit run app.py --server.port 8560 --server.address 127.0.0.1 --browser.gatherUsageStats false
pause
