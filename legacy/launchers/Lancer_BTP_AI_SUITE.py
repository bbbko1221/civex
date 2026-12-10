#!/usr/bin/env python3
"""
Lanceur BTP AI Suite
Demarre le backend FastAPI et le frontend Next.js
"""
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
BACKEND_DIR = BASE_DIR / "backend"
WEB_DIR = BASE_DIR / "web"

def check_command(cmd, name):
    try:
        subprocess.run([cmd, "--version"], capture_output=True, check=True, shell=True)
        print(f"[OK] {name}")
        return True
    except Exception:
        print(f"[ERREUR] {name} non trouve")
        return False

def free_port(port):
    try:
        result = subprocess.run(["netstat", "-ano"], capture_output=True, text=True, shell=True)
        for line in result.stdout.splitlines():
            if f":{port}" in line and "LISTENING" in line:
                parts = line.split()
                if len(parts) >= 5:
                    pid = parts[-1]
                    subprocess.run(["taskkill", "/PID", pid, "/F"], capture_output=True, shell=True)
    except Exception:
        pass

def main():
    print("=" * 50)
    print("  BTP AI Suite - Lancement")
    print("=" * 50)
    print()

    if not check_command("python", "Python"):
        input("Appuyez sur Entree pour fermer...")
        sys.exit(1)

    if not check_command("node", "Node.js"):
        input("Appuyez sur Entree pour fermer...")
        sys.exit(1)

    if not check_command("npm", "npm"):
        input("Appuyez sur Entree pour fermer...")
        sys.exit(1)

    print()
    print("[1/3] Verification des dependances...")

    # Install frontend deps
    if not (WEB_DIR / "node_modules").exists():
        print("[2/3] Installation frontend...")
        subprocess.run(["npm", "install"], cwd=WEB_DIR, shell=True, check=True)
        print("[OK] Dependances installees")
    else:
        print("[2/3] Dependances deja presentes")

    print()
    print("[3/3] Lancement des services...")

    free_port(8000)
    free_port(3000)

    print("  - Backend: http://localhost:8000")
    subprocess.Popen(
        [sys.executable, "run.py"],
        cwd=BACKEND_DIR,
        shell=False,
        creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0,
    )

    print("  - Attente backend...")
    for _ in range(20):
        time.sleep(1)
        try:
            import urllib.request
            urllib.request.urlopen("http://localhost:8000/health", timeout=2)
            break
        except Exception:
            pass

    print("  - Frontend: http://localhost:3000")
    subprocess.Popen(
        ["npm", "run", "dev"],
        cwd=WEB_DIR,
        shell=True,
        creationflags=subprocess.CREATE_NEW_CONSOLE if sys.platform == "win32" else 0,
    )

    print("  - Attente frontend...")
    for _ in range(30):
        time.sleep(1)
        try:
            import urllib.request
            urllib.request.urlopen("http://localhost:3000", timeout=2)
            break
        except Exception:
            pass

    print()
    print("=" * 50)
    print("  Application lancee !")
    print("=" * 50)
    print("  Frontend: http://localhost:3000")
    print("  Backend:  http://localhost:8000")
    print("  Docs:     http://localhost:8000/docs")
    print()
    webbrowser.open("http://localhost:3000")

    input("Appuyez sur Entree pour fermer...")

if __name__ == "__main__":
    main()
