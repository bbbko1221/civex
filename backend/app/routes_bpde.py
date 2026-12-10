"""Comparaison BPDE ↔ offre, branchée sur l'étape appel d'offres (phase 5)."""
from __future__ import annotations

import re
import tempfile
import uuid
from dataclasses import asdict
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session as OrmSession

from .deps import enforce, get_db, require_user
from .models import User

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

REPORT_RE = re.compile(r"^bpde_\d+_[a-f0-9]{32}\.xlsx$")

router = APIRouter(prefix="/api/projects", tags=["bpde"])


def _write_temp(upload: UploadFile, suffix: str = ".xlsx") -> Path:
    handle, name = tempfile.mkstemp(suffix=suffix)
    with open(handle, "wb") as stream:
        stream.write(upload.file.read())
    return Path(name)


@router.post("/{project_id}/steps/appel_d_offres/bpde/compare", status_code=201)
async def compare_bpde(
    project_id: int,
    bpde: UploadFile = File(...),
    offer: UploadFile = File(...),
    offer_label: str | None = Form(None),
    user: User = Depends(require_user),
    db: OrmSession = Depends(get_db),
):
    enforce(db, user, "write", project_id, "appel_d_offres")

    from src.core.math_engine import MathematicalEngine

    bpde_path = _write_temp(bpde)
    offer_path = _write_temp(offer)
    try:
        engine = MathematicalEngine()
        try:
            bpde_df = engine.load_bpde(bpde_path)
            offer_df = engine.load_offer(offer_path)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Fichier illisible : {exc}") from exc

        results = engine.compare(bpde_df, offer_df)
        summary = engine.summary

        filename = f"bpde_{project_id}_{uuid.uuid4().hex}.xlsx"
        report_path = OUTPUT_DIR / filename
        engine.export_excel(report_path)
    finally:
        bpde_path.unlink(missing_ok=True)
        offer_path.unlink(missing_ok=True)

    return {
        "summary": summary,
        "lines": [asdict(result) for result in results],
        "report_filename": filename,
        "offer_label": (offer_label or offer.filename or "Offre").strip()[:120],
    }


@router.get("/{project_id}/bpde/report/{filename}")
def download_bpde_report(
    project_id: int,
    filename: str,
    user: User = Depends(require_user),
    db: OrmSession = Depends(get_db),
):
    enforce(db, user, "read", project_id, "appel_d_offres")
    if not REPORT_RE.match(filename):
        raise HTTPException(status_code=400, detail="Nom de rapport invalide")
    path = OUTPUT_DIR / filename
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Rapport introuvable")
    return FileResponse(
        path,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        filename=filename,
    )
