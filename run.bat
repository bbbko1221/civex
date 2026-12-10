@echo off
setlocal
cd /d "%~dp0"
title CIVEX - Lancement

echo.
echo ============================================================
echo   CIVEX - Lancement (API 127.0.0.1:8000 + Web 127.0.0.1:3000)
echo ============================================================
echo.

set "PYEXE=%~dp0.venv\Scripts\python.exe"
if not exist "%PYEXE%" (
    echo [ATTENTION] ".venv" introuvable : utilisation de "python" du PATH.
    echo             Lancer "setup.bat" pour une installation reproductible.
    set "PYEXE=python"
)

if not exist "%~dp0web\node_modules" (
    echo [ERREUR] "web\node_modules" absent. Lancer d'abord "setup.bat".
    pause
    exit /b 1
)

echo [1/5] Base de donnees et comptes de demonstration...
"%PYEXE%" -m backend.app.seed
if errorlevel 1 (
    echo [ERREUR] PostgreSQL est-il demarre ? Lancer "setup.bat" ou verifier le service.
    pause
    exit /b 1
)

echo.
echo [2/5] Demarrage de l'API sur 127.0.0.1:8000...
start "CIVEX API - 8000" /D "%~dp0" cmd /k ""%PYEXE%" "%~dp0backend\run.py""

echo [3/5] Demarrage du frontend sur 127.0.0.1:3000...
start "CIVEX Web - 3000" /D "%~dp0web" cmd /k "npm run dev -- -H 127.0.0.1"

echo.
echo [4/5] Attente de l'API (http://127.0.0.1:8000/health)...
set /a TENTATIVES=0
:attente_api
powershell -NoProfile -Command "try { $r = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:8000/health' -TimeoutSec 2; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }" >nul 2>&1
if not errorlevel 1 goto :api_prete
set /a TENTATIVES+=1
if %TENTATIVES% GEQ 40 (
    echo [ATTENTION] API indisponible apres 40 tentatives. Voir la fenetre "CIVEX API - 8000".
    goto :ouvrir
)
ping 127.0.0.1 -n 2 >nul
goto :attente_api

:api_prete
echo [OK] API disponible.

echo.
echo [5/5] Attente du frontend (http://127.0.0.1:3000)...
set /a TENTATIVES=0
:attente_web
powershell -NoProfile -Command "try { $r = Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:3000/login' -TimeoutSec 2; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }" >nul 2>&1
if not errorlevel 1 goto :ouvrir
set /a TENTATIVES+=1
if %TENTATIVES% GEQ 90 (
    echo [ATTENTION] Frontend indisponible apres 90 tentatives. Voir la fenetre "CIVEX Web - 3000".
    goto :ouvrir
)
ping 127.0.0.1 -n 2 >nul
goto :attente_web

:ouvrir
echo.
echo Ouverture de CIVEX : http://127.0.0.1:3000
start "" "http://127.0.0.1:3000"
echo.
echo Comptes de demonstration :
echo   CEO        : ceo@civex.ma        / CeoPass123!
echo   Chef projet: cdp@civex.ma        / CdpPass123!
echo   Ingenieur  : ingenieur@civex.ma  / IngPass123!
echo   Technicien : technicien@civex.ma / TechPass123!
echo   Marches    : marches@civex.ma    / MarchePass123!
echo.
echo Fermer les fenetres "CIVEX API" et "CIVEX Web" pour arreter.
exit /b 0
