@echo off
echo Starting npm test...
npm --version >nul 2>&1
echo After npm check
if errorlevel 1 (
    echo npm FAILED
) else (
    echo npm OK
)
pause
