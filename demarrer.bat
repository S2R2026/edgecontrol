@echo off
REM Demarrage d EdgeControl : http://127.0.0.1:5000 (fermez cette fenetre pour arreter)
cd /d "%~dp0"
call "%~dp0preparer.bat" || (pause & exit /b 1)
if "%EDGE_PORT%"=="" set EDGE_PORT=5000
start "" http://127.0.0.1:%EDGE_PORT%
%PY% run.py
pause
