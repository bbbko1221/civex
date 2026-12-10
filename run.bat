@echo off
setlocal
cd /d "%~dp0"
title CIVEX v2 - Lancement

echo.
echo ============================================================
echo  CIVEX v2 - RUN (backend :8000 + frontend :3000)
echo ============================================================
echo.

set "PYEXE=.venv\Scripts\python.exe"
if not exist "%PYEXE%" (
    echo [ATTENTION] ".venv" introuvable : utilisation de "python" du PATH.
    echo             Lancer "setup.bat" pour une installation reproductible.
    set "PYEXE=python"
)

echo [1/4] Backend : "backend\run.py" (port 8000)...
start "CIVEX Backend - 8000" /D "%~dp0" cmd /k ""%PYEXE%" "%~dp0backend\run.py""

echo [2/4] Frontend : "npm run dev" dans "web" (port 3000)...
start "CIVEX Frontend - 3000" /D "%~dp0web" cmd /k "npm run dev"

echo.
echo [3/4] Attente de "http://localhost:8000/health" (30 tentatives, ~60s)...
set /a TENTATIVES=0

:attente_health
powershell -NoProfile -Command "try { $r = Invoke-WebRequest -UseBasicParsing -Uri 'http://localhost:8000/health' -TimeoutSec 2; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }" >nul 2>&1
if not errorlevel 1 goto :backend_pret
set /a TENTATIVES+=1
if %TENTATIVES% GEQ 30 (
    echo [ATTENTION] /health toujours indisponible apres 30 tentatives.
    echo             Verifier la fenetre "CIVEX Backend - 8000" et le port 8000.
    goto :ouvrir_navigateur
)
ping 127.0.0.1 -n 3 >nul
goto :attente_health

:backend_pret
echo [OK] Backend disponible sur "http://localhost:8000".

:ouvrir_navigateur
echo.
echo [4/4] Ouverture de "http://localhost:3000"...
start "" "http://localhost:3000"
echo.
echo Les deux serveurs tournent dans leurs fenetres dédiées.
echo Fermer ces fenetres pour les arreter.
exit /b 0
