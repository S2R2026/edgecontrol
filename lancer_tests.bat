@echo off
REM ======================================================================
REM  EdgeControl - tests de performance (plan de 68 tests)
REM  Fichier de lancement unique. Resultats : resultats_tests\
REM
REM    lancer_tests.bat                 tests pas encore termines (profil complet)
REM    lancer_tests.bat rapide          verification rapide de tout le plan (quelques minutes)
REM    lancer_tests.bat tout            relance tous les tests
REM    lancer_tests.bat GP-01 B-01     tests choisis (+ dependances)
REM    lancer_tests.bat D               un axe : GP, CK, GC, AR ou A a F
REM    lancer_tests.bat etat            etat des tests
REM    lancer_tests.bat plan            plan de tests
REM    lancer_tests.bat nettoyer        efface tous les resultats
REM  Option : --jobs N (nombre de processus, defaut : nombre de coeurs)
REM ======================================================================
cd /d "%~dp0"
set PYTHONUTF8=1
call "%~dp0preparer.bat" || (pause & exit /b 1)
%PY% -m campaign.lancer %*
echo.
echo Resultats : %~dp0resultats_tests
pause
