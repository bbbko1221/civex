"""
Vérification de l'installation portable de BTP AI Suite
"""
from __future__ import annotations

import sys
from pathlib import Path

project_root = Path(__file__).parent.parent


def check_python():
    version = sys.version_info
    if version < (3, 11):
        print(f"ERREUR: Python 3.11+ requis, version actuelle: {version.major}.{version.minor}")
        return False
    print(f"OK - Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_dependencies():
    deps = {
        "customtkinter": "CustomTkinter",
        "PIL": "Pillow",
        "pandas": "Pandas",
        "numpy": "NumPy",
        "openpyxl": "OpenPyXL",
        "pdfplumber": "PDFPlumber",
    }
    all_ok = True
    for mod, name in deps.items():
        try:
            __import__(mod)
            print(f"  OK - {name}")
        except ImportError:
            print(f"  ERREUR - {name} manquant (pip install {name})")
            all_ok = False
    return all_ok


def check_files():
    files = [
        "test_app.py",
        "run_desktop.py",
        "btp_ai_suite.ico",
        "src/ui/btpaisuite/main.py",
        "src/core/math_engine.py",
        "src/agents/legal_agent.py",
    ]
    all_ok = True
    for f in files:
        path = project_root / f
        if path.exists():
            print(f"  OK - {f}")
        else:
            print(f"  ERREUR - {f} manquant")
            all_ok = False
    return all_ok


def check_directories():
    dirs = ["src", "src/ui", "src/ui/btpaisuite", "src/mcp", "src/orchestrator", "src/core", "src/agents", "tests", "data", "deploy"]
    all_ok = True
    for d in dirs:
        path = project_root / d
        if path.exists() and path.is_dir():
            print(f"  OK - {d}/")
        else:
            print(f"  ERREUR - {d}/ manquant")
            all_ok = False
    return all_ok


def main():
    print("=" * 50)
    print("  BTP AI Suite - Verification installation")
    print("=" * 50)
    print()

    print("[1/4] Python:")
    py_ok = check_python()
    print()

    print("[2/4] Dependances:")
    deps_ok = check_dependencies()
    print()

    print("[3/4] Fichiers requis:")
    files_ok = check_files()
    print()

    print("[4/4] Dossiers requis:")
    dirs_ok = check_directories()
    print()

    if py_ok and deps_ok and files_ok and dirs_ok:
        print("=" * 50)
        print("  INSTALLATION OK - Tout est pret")
        print("=" * 50)
        print()
        print("Lancez l'application avec:")
        print("  python test_app.py")
        print()
        return 0
    else:
        print("=" * 50)
        print("  INSTALLATION INCOMPLETE")
        print("=" * 50)
        print()
        print("Corrigez les erreurs ci-dessus, puis relancez ce script")
        print()
        return 1


if __name__ == "__main__":
    sys.exit(main())
