@echo off
setlocal
cd /d "%~dp0"
title CIVEX - Lanceur

if not exist ".venv\Scripts\python.exe" (
    echo Premiere utilisation : installation de CIVEX...
    call "%~dp0setup.bat"
    exit /b
)

call "%~dp0run.bat"
