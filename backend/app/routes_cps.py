"""Génération locale d'un CPS et indexation dans le RAG (démonstration)."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session as OrmSession

from .cps import build_cps
from .deps import enforce, get_db, require_user
from .models import Project, RagChunk, RagSource, User
from .rag.retrieval import chunk_document

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

router = APIRouter(prefix="/api/projects", tags=["cps"])


class CpsRequest(BaseModel):
    maitre_ouvrage: str | None = None
    reference: str | None = None
    budget: float | None = None
    delai_jours: int = 120


@router.post("/{project_id}/cps/generate")
def generate_cps(
    project_id: int,
    payload: CpsRequest,
    user: User = Depends(require_user),
    db: OrmSession = Depends(get_db),
):
    # Génération rattachée à l'étape appel d'offres (service des marchés).
    enforce(db, user, "write", project_id, "appel_d_offres")

    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Projet introuvable")

    delai = max(15, min(int(payload.delai_jours or 120), 720))
    content = build_cps(
        project_name=project.name,
        location=project.location,
        maitre_ouvrage=payload.maitre_ouvrage,
        reference=payload.reference,
        budget=payload.budget,
        delai_jours=delai,
    )

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"cps_{project_id}_{stamp}.txt"
    (OUTPUT_DIR / filename).write_text(content, encoding="utf-8")

    # Indexe (ou remplace) le CPS dans le RAG du projet.
    title = f"CPS généré — {project.name}"
    existing = (
        db.query(RagSource)
        .filter(RagSource.project_id == project_id, RagSource.title == title)
        .first()
    )
    if existing is not None:
        db.query(RagChunk).filter(RagChunk.source_id == existing.id).delete()
        db.delete(existing)
        db.flush()

    source = RagSource(
        project_id=project_id,
        title=title,
        filename=filename,
        version=stamp,
        status="a_valider",
        uploaded_by=user.id,
    )
    db.add(source)
    db.flush()
    chunks = list(chunk_document(content))
    for ordinal, (article, page, chunk_text) in enumerate(chunks):
        db.add(
            RagChunk(
                source_id=source.id,
                ordinal=ordinal,
                article=article,
                page=page,
                content=chunk_text,
            )
        )
    db.commit()

    return {
        "filename": filename,
        "title": title,
        "content": content,
        "articles": len(chunks),
        "delai_jours": delai,
        "warning": "Génération locale simulée — document à valider par l'ingénieur.",
    }
