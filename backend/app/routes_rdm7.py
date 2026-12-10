"""Outils RDM7 : validation, aperçu .POR, état. Exécution réelle indisponible ici."""
from __future__ import annotations

import re
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException

from .deps import require_user
from .models import User
from .rdm7 import RdmModel, build_por, check_availability, summarize

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

router = APIRouter(prefix="/api/rdm7", tags=["rdm7"])


@router.get("/status")
def status(user: User = Depends(require_user)):
    return check_availability()


@router.post("/validate")
def validate_model(model: RdmModel, user: User = Depends(require_user)):
    return {"valid": True, "summary": summarize(model), "name": model.name}


@router.post("/por")
def generate_por(model: RdmModel, user: User = Depends(require_user)):
    content = build_por(model)
    safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", model.name)[:60] or "modele"
    filename = f"rdm7_{safe_name}.por"
    (OUTPUT_DIR / filename).write_text(content, encoding="utf-8")
    return {
        "filename": filename,
        "content": content,
        "warning": "Format .POR provisoire : à vérifier avec la version RDM7 installée.",
        "summary": summarize(model),
    }


@router.post("/run")
def run_model(user: User = Depends(require_user)):
    if user.role not in ("ceo", "cdp", "ingenieur"):
        raise HTTPException(status_code=403, detail="Accès refusé")
    availability = check_availability()
    if not availability["available"]:
        raise HTTPException(status_code=503, detail=availability["reason"])
    # Le logiciel est présent mais l'automatisation d'interface n'est pas
    # activée dans cet environnement : on ne simule aucun résultat.
    raise HTTPException(
        status_code=501,
        detail="Automatisation d'interface RDM7 non activée (pywinauto non configuré)",
    )
