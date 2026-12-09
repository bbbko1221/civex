#!/usr/bin/env python3
"""
Lanceur Backend BTP AI Suite
"""
import sys
from pathlib import Path

# Ajouter le repertoire racine du projet au path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

print(f"PYTHONPATH: {sys.path[0]}")

# Maintenant lancer l'application
from backend.app.main import app
import uvicorn

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
