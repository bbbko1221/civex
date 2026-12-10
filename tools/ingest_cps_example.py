"""Indexe l'exemple de CPS marocain dans le RAG pour une démonstration rapide.

Usage : python tools/ingest_cps_example.py
Idempotent : remplace la source précédente du même titre.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.db import create_all, get_session_factory  # noqa: E402
from backend.app.models import Project, RagChunk, RagSource, User  # noqa: E402
from backend.app.rag.retrieval import chunk_document  # noqa: E402

SAMPLE = ROOT / "data" / "samples" / "cps_maroc_exemple.txt"
TITLE = "CPS exemple — RN12 (démonstration)"


def main() -> None:
    if not SAMPLE.is_file():
        raise SystemExit(f"Fichier introuvable : {SAMPLE}")

    create_all()
    db = get_session_factory()()
    try:
        project = db.query(Project).filter(Project.name == "RN12 Test").first()
        ceo = db.query(User).filter(User.email == "ceo@civex.ma").first()

        existing = db.query(RagSource).filter(RagSource.title == TITLE).first()
        if existing is not None:
            db.query(RagChunk).filter(RagChunk.source_id == existing.id).delete()
            db.delete(existing)
            db.commit()

        text = SAMPLE.read_text(encoding="utf-8")
        source = RagSource(
            project_id=project.id if project else None,
            title=TITLE,
            filename=SAMPLE.name,
            version="2026-demo",
            status="en_vigueur",
            uploaded_by=ceo.id if ceo else None,
        )
        db.add(source)
        db.flush()

        chunks = list(chunk_document(text))
        for ordinal, (article, page, content) in enumerate(chunks):
            db.add(RagChunk(source_id=source.id, ordinal=ordinal, article=article, page=page, content=content))
        db.commit()
        print(f"CPS indexé : {len(chunks)} articles (projet {project.id if project else 'global'}).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
