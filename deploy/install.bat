@echo off
chcp 65001 >nul
title BTP AI Suite - Installation et lancement
echo.
echo ========================================
echo   BTP AI Suite - Deploiement portable
echo ========================================
echo.

set "SCRIPT_DIR=%~dp0"
set "PYTHON_SCRIPT=%SCRIPT_DIR%test_app.py"

echo [1/3] Verification de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python 3.11+ n'est pas installe ou pas dans le PATH
    echo Telechargez Python sur https://www.python.org/downloads/
    pause
    exit /b 1
)
python --version
echo OK - Python detecte
echo.

echo [2/3] Installation des dependances...
cd /d "%SCRIPT_DIR%"
python -m pip install -q --upgrade pip
python -m pip install -q -r "%SCRIPT_DIR%requirements.txt"
if errorlevel 1 (
    echo ERREUR: Impossible d'installer les dependances
    pause
    exit /b 1
)
echo OK - Dependances installees
echo.

echo [3/3] Creation des raccourcis...
python "%SCRIPT_DIR%create_shortcuts.py"
if errorlevel 1 (
    echo ATTENTION: Impossible de creer les raccourcis automatiquement
    echo Vous pouvez lancer l'application avec: python test_app.py
) else (
    echo OK - Raccourcis crees
)
echo.

echo ========================================
echo   Installation terminee !
echo ========================================
echo.
echo Lancez l'application via:
echo   - Bureau: BTP AI Suite
echo   - Menu Demarrer: BTP AI Suite
echo   - Ou directement: python test_app.py
echo.
pause