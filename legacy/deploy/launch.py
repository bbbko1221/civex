"""
Lanceur portable BTP AI Suite
Affiche un menu simple pour choisir le mode de lancement
"""
from __future__ import annotations

import sys
import subprocess
from pathlib import Path

project_root = Path(__file__).parent.parent


def main():
    print("=" * 50)
    print("  BTP AI Suite - Lanceur portable")
    print("=" * 50)
    print()
    print("1. Verification + Lancement (recommande)")
    print("2. Lancement direct")
    print("3. Verification seulement")
    print("4. Quitter")
    print()

    choice = input("Votre choix (1-4): ").strip()

    if choice == "1":
        print("\nLancement avec verification...")
        subprocess.run([sys.executable, str(project_root / "test_app.py")])
    elif choice == "2":
        print("\nLancement direct...")
        subprocess.run([sys.executable, str(project_root / "run_desktop.py")])
    elif choice == "3":
        print("\nVerification...")
        result = subprocess.run([sys.executable, str(project_root / "deploy" / "verify_install.py")])
        sys.exit(result.returncode)
    elif choice == "4":
        print("Au revoir !")
        sys.exit(0)
    else:
        print("Choix invalide")
        sys.exit(1)


if __name__ == "__main__":
    main()
