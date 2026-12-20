@echo off
REM ======================================================================
REM  EdgeControl - TOUT LANCER : execute le plan complet des 68 tests
REM  Double-cliquez sur ce fichier. Aucune option a saisir.
REM   1. installe Python local (.venv) et les dependances si necessaire
REM   2. lance les 68 tests (profil complet, environ 6 a 8 h)
REM      - si la campagne a ete interrompue, elle reprend ou elle s etait arretee
REM   3. ecrit tous les resultats dans resultats_tests\ et ouvre le dossier
REM ======================================================================
cd /d "%~dp0"
set PYTHONUTF8=1
title EdgeControl - plan de tests complet

echo [1/3] Preparation de Python et des dependances...
call "%~dp0preparer.bat" || (pause & exit /b 1)

echo.
echo [2/3] Lancement des 68 tests (profil complet). Ne fermez pas cette fenetre.
echo       Gardez le PC allume : la mise en veille suspend les calculs.
echo       Debut : %date% %time%
echo.
%PY% -m campaign.lancer
set CODE=%errorlevel%

echo.
echo [3/3] Termine : %date% %time%
echo       Resultats : %~dp0resultats_tests
echo       Fichier de synthese : resultats_tests\RESULTATS_TESTS.xlsx
if exist "resultats_tests" start "" "%~dp0resultats_tests"
if not "%CODE%"=="0" echo ATTENTION : au moins un test a echoue (voir resultats_tests\<ID>\error.txt). Relancez ce fichier pour reprendre.
pause
