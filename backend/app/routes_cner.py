"""Ressources CNER et import des recueils de trafic (phase 8)."""
from __future__ import annotations

import csv
import io

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session as OrmSession

from .deps import get_db, require_user
from .models import TrafficRecord, User

router = APIRouter(prefix="/api/cner", tags=["cner"])

# Aucune API publique CNER connue : on renvoie vers le portail officiel.
# Les sous-applications (SIR, PR Tracker, Inforoute…) sont accessibles depuis
# le portail, avec authentification.
CNER_RESOURCES = [
    {"key": "portal", "label": "Portail CNER", "url": "https://www.cner.ma", "requires_login": False},
    {"key": "sir", "label": "SIR — Système d'information routière", "url": "https://www.cner.ma", "requires_login": True},
    {"key": "pr_tracker", "label": "PR Tracker", "url": "https://www.cner.ma", "requires_login": True},
    {"key": "inforoute", "label": "Inforoute", "url": "https://www.cner.ma", "requires_login": True},
    {"key": "documents", "label": "Valise documentaire", "url": "https://www.cner.ma", "requires_login": True},
    {"key": "traffic", "label": "Recueils de trafic et d'accidents", "url": "https://www.cner.ma", "requires_login": True},
]

IMPORT_ROLES = {"ceo", "cdp", "ingenieur", "service_marche"}
REQUIRED_COLUMNS = {"year", "road", "section", "tmg"}


@router.get("/resources")
def list_resources(user: User = Depends(require_user)):
    return {
        "resources": CNER_RESOURCES,
        "note": "Pas d'API publique : liens via le portail officiel, accès authentifié.",
    }


@router.post("/traffic/import", status_code=201)
async def import_traffic(
    file: UploadFile = File(...),
    user: User = Depends(require_user),
    db: OrmSession = Depends(get_db),
):
    if user.role not in IMPORT_ROLES:
        raise HTTPException(status_code=403, detail="Accès refusé")

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Fichier vide")

    text = data.decode("utf-8-sig", errors="ignore")
    first_line = text.splitlines()[0] if text.splitlines() else ""
    delimiter = ";" if ";" in first_line and "," not in first_line else ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delimiter)
    fieldnames = {(name or "").strip().lower() for name in (reader.fieldnames or [])}
    if not REQUIRED_COLUMNS.issubset(fieldnames):
        raise HTTPException(
            status_code=400,
            detail="Colonnes requises : year, road, section, tmg",
        )

    rows: list[dict] = []
    errors: list[str] = []
    for line_number, row in enumerate(reader, start=2):
        normalized = {(key or "").strip().lower(): (value or "").strip() for key, value in row.items()}
        try:
            year = int(normalized["year"])
            tmg = int(normalized["tmg"])
            road = normalized["road"]
            section = normalized["section"]
        except (KeyError, ValueError):
            errors.append(f"Ligne {line_number}: valeurs invalides")
            continue
        if not (1900 <= year <= 2100) or not road or not section or tmg < 0:
            errors.append(f"Ligne {line_number}: année, route, section ou TMG invalide")
            continue
        rows.append({"year": year, "road": road, "section": section, "tmg": tmg})

    if errors:
        raise HTTPException(status_code=400, detail="; ".join(errors[:10]))
    if not rows:
        raise HTTPException(status_code=400, detail="Aucune ligne exploitable")

    imported = 0
    updated = 0
    for item in rows:
        existing = (
            db.query(TrafficRecord)
            .filter(
                TrafficRecord.year == item["year"],
                TrafficRecord.road == item["road"],
                TrafficRecord.section == item["section"],
            )
            .first()
        )
        if existing is None:
            db.add(
                TrafficRecord(
                    year=item["year"],
                    road=item["road"],
                    section=item["section"],
                    tmg=item["tmg"],
                    source=file.filename,
                    created_by=user.id,
                )
            )
            imported += 1
        else:
            existing.tmg = item["tmg"]
            existing.source = file.filename
            updated += 1
    db.commit()

    return {"imported": imported, "updated": updated, "total": len(rows)}


@router.get("/traffic")
def list_traffic(user: User = Depends(require_user), db: OrmSession = Depends(get_db)):
    rows = db.query(TrafficRecord).order_by(TrafficRecord.year.desc(), TrafficRecord.road).all()
    return [
        {
            "id": row.id,
            "year": row.year,
            "road": row.road,
            "section": row.section,
            "tmg": row.tmg,
            "source": row.source,
        }
        for row in rows
    ]
