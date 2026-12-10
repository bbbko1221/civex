@echo off
setlocal
cd /d "%~dp0"
title CIVEX v2 - Installation reproductible

echo.
echo ============================================================
echo  CIVEX v2 - SETUP (installation en une seule commande)
echo ============================================================
echo.

echo [0/6] Verification des prerequis...
where python >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python introuvable dans le PATH. Installer Python 3.11+ puis relancer "setup.bat".
    goto :echec
)
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)"
if errorlevel 1 (
    echo [ERREUR] Python 3.11+ requis.
    python --version
    goto :echec
)
python --version

where node >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Node.js introuvable dans le PATH.
    goto :echec
)
node --version

where npm >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] npm introuvable dans le PATH.
    goto :echec
)
call npm --version

echo.
echo [1/6] Environnement virtuel ".venv"...
if not exist ".venv\Scripts\python.exe" (
    python -m venv ".venv"
    if errorlevel 1 (
        echo [ERREUR] Creation de ".venv" impossible.
        goto :echec
    )
) else (
    echo ".venv" deja present, etape ignoree.
)

echo.
echo [2/6] Dependances Python (requirements.txt)...
".venv\Scripts\python.exe" -m pip install -r "requirements.txt"
if errorlevel 1 (
    echo [ERREUR] Installation des dependances Python impossible.
    goto :echec
)

echo.
echo [3/6] Dependances frontend...
if not exist "web\node_modules" (
    pushd "web"
    call npm ci
    if errorlevel 1 (
        popd
        echo [ERREUR] npm ci a echoue dans "web".
        goto :echec
    )
    popd
) else (
    echo "web\node_modules" deja present, npm ci ignore.
)

echo.
echo [4/6] Fichiers de configuration...
if not exist "config\.env" (
    copy /Y "config\.env.example" "config\.env" >nul
    if errorlevel 1 (
        echo [ERREUR] Copie de "config\.env.example" impossible.
        goto :echec
    )
    echo "config/.env" cree (aucun secret). Renseigner OPENROUTER_API_KEY si necessaire.
) else (
    echo "config/.env" deja present, non ecrase.
)
if not exist "web\.env.local" (
    copy /Y "web\.env.local.example" "web\.env.local" >nul
    if errorlevel 1 (
        echo [ERREUR] Copie de "web\.env.local.example" impossible.
        goto :echec
    )
    echo "web/.env.local" cree (jeton Cesium vide).
) else (
    echo "web/.env.local" deja present, non ecrase.
)

echo.
echo [5/7] Base PostgreSQL et comptes de demonstration...
".venv\Scripts\python.exe" -m backend.app.seed
if errorlevel 1 (
    echo [ERREUR] PostgreSQL indisponible ou initialisation impossible.
    echo          Demarrer le service PostgreSQL puis relancer "setup.bat".
    goto :echec
)

echo.
echo [6/7] Tests ("pytest -q tests")...
".venv\Scripts\python.exe" -m pytest -q "tests"
if errorlevel 1 (
    echo [ERREUR] Les tests ont echoue. L'application n'est pas lancee.
    goto :echec
)

echo.
echo [7/7] Lancement de l'application...
call "run.bat"
exit /b 0

:echec
echo.
echo [ECHEC] Installation interrompue. Corriger les points ci-dessus puis relancer "setup.bat".
exit /b 1
