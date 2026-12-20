@echo off
REM Installation d EdgeControl : environnement Python local et dependances (a faire une seule fois)
cd /d "%~dp0"
call "%~dp0preparer.bat" || (pause & exit /b 1)
echo.
echo Installation terminee (Python utilise : %PY%). Lancez demarrer.bat
pause
