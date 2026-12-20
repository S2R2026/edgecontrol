@echo off
REM ======================================================================
REM  EdgeControl - preparation de Python (appele par installer, demarrer,
REM  tout_lancer et lancer_tests). Definit PY = interpreteur a utiliser.
REM   1. environnement local .venv avec pip (repare s il est incomplet)
REM   2. sinon, Python du systeme (installation --user des dependances)
REM   3. verifie que flask, cryptography, matplotlib et openpyxl s importent
REM ======================================================================
cd /d "%~dp0"
set "PY="
set "PYBASE="
set "EDGE_DEPS=import flask, cryptography, matplotlib, openpyxl"

REM --- Python de base : lanceur py, sinon python
where py >nul 2>nul && py -3 -c "import sys" >nul 2>nul && set "PYBASE=py -3"
if not defined PYBASE where python >nul 2>nul && python -c "import sys" >nul 2>nul && set "PYBASE=python"
if not defined PYBASE goto :nopython

REM --- deja pret ?
if exist ".venv\Scripts\python.exe" ".venv\Scripts\python.exe" -c "%EDGE_DEPS%" >nul 2>nul && (set "PY=.venv\Scripts\python.exe" & goto :ok)

REM --- environnement local .venv
if not exist ".venv\Scripts\python.exe" (
    echo [Python] Creation de l environnement local .venv ...
    %PYBASE% -m venv .venv
)
if not exist ".venv\Scripts\python.exe" goto :system
".venv\Scripts\python.exe" -m pip --version >nul 2>nul && goto :venvpip
echo [Python] pip absent de .venv : reparation avec ensurepip ...
".venv\Scripts\python.exe" -m ensurepip --upgrade --default-pip >nul 2>nul
".venv\Scripts\python.exe" -m pip --version >nul 2>nul && goto :venvpip
echo [Python] Reparation impossible : nouvel environnement .venv ...
rmdir /s /q ".venv" 2>nul
%PYBASE% -m venv --clear .venv
if exist ".venv\Scripts\python.exe" ".venv\Scripts\python.exe" -m ensurepip --upgrade --default-pip >nul 2>nul
if exist ".venv\Scripts\python.exe" ".venv\Scripts\python.exe" -m pip --version >nul 2>nul && goto :venvpip
echo [Python] .venv sans pip : utilisation du Python du systeme.
rmdir /s /q ".venv" 2>nul
goto :system

:venvpip
echo [Python] Installation des dependances dans .venv ...
".venv\Scripts\python.exe" -m pip install --upgrade pip >nul 2>nul
".venv\Scripts\python.exe" -m pip install -r requirements.txt
".venv\Scripts\python.exe" -c "%EDGE_DEPS%" >nul 2>nul && (set "PY=.venv\Scripts\python.exe" & goto :ok)
goto :depsfail

:system
%PYBASE% -c "%EDGE_DEPS%" >nul 2>nul && (set "PY=%PYBASE%" & goto :ok)
%PYBASE% -m pip --version >nul 2>nul || %PYBASE% -m ensurepip --upgrade --user >nul 2>nul
%PYBASE% -m pip --version >nul 2>nul || goto :nopip
echo [Python] Installation des dependances pour l utilisateur (pip --user) ...
%PYBASE% -m pip install --user -r requirements.txt
%PYBASE% -c "%EDGE_DEPS%" >nul 2>nul && (set "PY=%PYBASE%" & goto :ok)
goto :depsfail

:ok
set PYTHONUTF8=1
exit /b 0

:nopython
echo.
echo ERREUR : Python introuvable. Installez Python 3.10 ou plus recent depuis https://www.python.org
echo          en cochant "Add python.exe to PATH" et "pip".
exit /b 1

:nopip
echo.
echo ERREUR : pip est absent de votre installation de Python et ne peut pas etre installe automatiquement.
echo          Reinstallez Python depuis https://www.python.org (installateur Windows, pas le Microsoft Store)
echo          en laissant cochee l option "pip", puis relancez ce fichier.
exit /b 1

:depsfail
echo.
echo ERREUR : les dependances (requirements.txt) n ont pas pu etre installees.
echo          Verifiez la connexion Internet (ou le proxy), puis relancez ce fichier.
exit /b 1
