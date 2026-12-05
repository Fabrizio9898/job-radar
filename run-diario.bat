@echo off
cd /d "%~dp0"
if not exist "postulaciones" mkdir "postulaciones"
echo === %DATE% %TIME% === >> "postulaciones\historial-diario.log"
".venv\Scripts\python.exe" "scripts\diario.py" %* >> "postulaciones\historial-diario.log" 2>&1
