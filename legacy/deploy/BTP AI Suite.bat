@echo off
chcp 65001 >nul
title BTP AI Suite

set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

echo.
echo Lancement de BTP AI Suite...
echo.

python "%SCRIPT_DIR%run_desktop.py"

if errorlevel 1 (
    echo.
    echo ERREUR: Impossible de lancer l'application
    echo Verifiez que Python 3.11+ est installe
    pause
)
