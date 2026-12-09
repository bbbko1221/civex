@echo off
title BTP AI Suite
cd /d "%~dp0"

echo.
echo ========================================
echo   BTP AI Suite - Demarrage
echo ========================================
echo.

echo [DEBUG] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Python n'est pas installe.
    pause
    exit /b 1
)
echo [DEBUG] Python OK

echo [DEBUG] Checking Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] Node.js n'est pas installe.
    pause
    exit /b 1
)
echo [DEBUG] Node.js OK

echo [DEBUG] Checking npm...
call npm --version >nul 2>&1
if errorlevel 1 (
    echo [ERREUR] npm n'est pas installe.
    pause
    exit /b 1
)
echo [DEBUG] npm OK

echo [OK] Python et Node.js sont installes
echo.

REM Check if ports are already in use
netstat -ano | findstr ":8000.*LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo [ATTENTION] Port 8000 deja utilise. Liberation...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000.*LISTENING"') do taskkill /PID %%a /F >nul 2>&1
    ping 127.0.0.1 -n 3 >nul
)

netstat -ano | findstr ":3000.*LISTENING" >nul 2>&1
if not errorlevel 1 (
    echo [ATTENTION] Port 3000 deja utilise. Liberation...
    for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":3000.*LISTENING"') do taskkill /PID %%a /F >nul 2>&1
    ping 127.0.0.1 -n 3 >nul
)

REM Install frontend dependencies if needed
echo [1/2] Verification des dependances...
echo.
if not exist "web\node_modules" (
    echo [2/2] Installation des dependances frontend...
    cd web
    call npm install
    if errorlevel 1 (
        echo [ERREUR] Installation npm echouee
        pause
        exit /b 1
    )
    cd ..
    echo [OK] Dependances installees
) else (
    echo [OK] Dependances frontend deja installees
)

echo.
echo [3/3] Lancement des services...
echo.

REM Start backend
echo   - Backend API: http://localhost:8000
start "BTP Backend" cmd /c "cd /d %~dp0backend && python run.py"

REM Wait for backend
echo   - Attente du backend...
:wait_backend
ping 127.0.0.1 -n 3 >nul
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:8000/health' -UseBasicParsing; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }"
if errorlevel 1 goto wait_backend

echo   - Backend pret
echo   - Documentation API : http://localhost:8000/docs
echo.

REM Start frontend
echo   - Frontend: http://localhost:3000
start "BTP Frontend" cmd /c "cd /d %~dp0web && npm run dev"

REM Wait for frontend
echo   - Attente du frontend...
:wait_frontend
ping 127.0.0.1 -n 3 >nul
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:3000' -UseBasicParsing; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }"
if errorlevel 1 goto wait_frontend

echo.
echo ========================================
echo   Application lancee !
echo ========================================
echo.
echo   Frontend: http://localhost:3000
echo   Backend:  http://localhost:8000
echo   Docs:     http://localhost:8000/docs
echo.
echo   Fermez cette fenetre pour arreter
echo.

pause
