#!/usr/bin/env python3
"""
Lanceur BTP AI Suite
Demarre le backend FastAPI et le frontend Next.js
"""
import subprocess
import sys
import os
import time
import webbrowser
from pathlib import Path

# Chemins
BASE_DIR = Path(__file__).parent.resolve()
BACKEND_DIR = BASE_DIR / "backend"
WEB_DIR = BASE_DIR / "web"

def check_dependencies():
    """Verifie les dependances"""
    errors = []

    # Check Python
    try:
        import fastapi
        print(f"[OK] FastAPI {fastapi.__version__}")
    except ImportError:
        errors.append("FastAPI non installe: pip install fastapi uvicorn")

    # Check Node
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True)
        print(f"[OK] Node.js {result.stdout.strip()}")
    except FileNotFoundError:
        errors.append("Node.js non installe. Installez Node.js 18+ depuis https://nodejs.org")

    # Check npm
    try:
        result = subprocess.run(["npm", "--version"], capture_output=True, text=True, shell=True)
        print(f"[OK] npm {result.stdout.strip()}")
    except (FileNotFoundError, Exception) as e:
        errors.append(f"npm non installe ou non accessible: {e}")

    if errors:
        print("\n[ERREURS]")
        for error in errors:
            print(f"  - {error}")
        return False
    return True

def install_frontend_deps():
    """Installe les dependances npm si necessaire"""
    node_modules = WEB_DIR / "node_modules"
    if not node_modules.exists():
        print("\n[INSTALL] Installation des dependances frontend...")
        subprocess.run(["npm", "install"], cwd=WEB_DIR, shell=True)
    else:
        print("\n[OK] Dependances frontend deja installees")

def start_backend():
    """Demarre le serveur backend"""
    print("\n[BACKEND] Demarrage du serveur API...")
    backend_cmd = [sys.executable, "run.py"]
    backend_proc = subprocess.Popen(
        backend_cmd,
        cwd=BACKEND_DIR,
        shell=False,
        creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0
    )
    return backend_proc

def start_frontend():
    """Demarre le serveur frontend"""
    print("\n[FRONTEND] Demarrage du serveur Next.js...")
    frontend_cmd = ["npm", "run", "dev"]
    frontend_proc = subprocess.Popen(
        frontend_cmd,
        cwd=WEB_DIR,
        shell=True,
        creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0
    )
    return frontend_proc

def main():
    print("=" * 50)
    print("  BTP AI Suite - Lanceur")
    print("=" * 50)

    # Check dependencies
    if not check_dependencies():
        input("\nAppuyez sur Entree pour fermer...")
        sys.exit(1)

    # Install frontend deps
    install_frontend_deps()

    # Start services
    backend_proc = start_backend()
    time.sleep(3)  # Wait for backend to start

    frontend_proc = start_frontend()
    time.sleep(5)  # Wait for frontend to start

    # Open browser
    print("\n[OK] Services demarres")
    print("  - Frontend: http://localhost:3000")
    print("  - Backend:  http://localhost:8000")
    print("  - API Docs: http://localhost:8000/docs")
    print("\nOuverture du navigateur...")
    webbrowser.open("http://localhost:3000")

    print("\nAppuyez sur Ctrl+C pour arreter les services")
    try:
        while True:
            time.sleep(1)
    except (KeyboardInterrupt, EOFError):
        print("\n\nArret des services...")
        backend_proc.terminate()
        frontend_proc.terminate()
        try:
            backend_proc.wait(timeout=5)
            frontend_proc.wait(timeout=5)
        except:
            pass
        print("Services arretes.")

if __name__ == "__main__":
    main()
