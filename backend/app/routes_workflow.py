"""Routes workflow : documents, éléments manquants et notifications."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session as OrmSession

from .deps import enforce, get_db, require_user
from .models import Document, DocumentVersion, Requirement, User
from .rbac import can, is_project_member
from .workflow import evaluate_project, open_notifications

router = APIRouter(prefix="/api/projects", tags=["workflow"])


class DocumentPayload(BaseModel):
    requirement_key: str
    filename: str
    label: str | None = None


def _membership_guard(db: OrmSession, user: User, project_id: int) -> None:
    if user.role != "ceo" and not is_project_member(db, user.id, project_id):
        raise HTTPException(status_code=403, detail="Accès refusé")


def _serialize(document: Document) -> dict:
    return {
        "id": document.id,
        "step": document.step_key,
        "requirement": document.requirement_key,
        "filename": document.filename,
        "status": document.status,
        "version": document.version,
    }


@router.get("/{project_id}/missing")
def list_missing(
    project_id: int, user: User = Depends(require_user), db: OrmSession = Depends(get_db)
):
    _membership_guard(db, user, project_id)
    missing = evaluate_project(db, project_id)
    return [item for item in missing if can(db, user, "read", project_id, item["step"])]


@router.get("/{project_id}/notifications")
def list_notifications(
    project_id: int, user: User = Depends(require_user), db: OrmSession = Depends(get_db)
):
    _membership_guard(db, user, project_id)
    notifications = open_notifications(db, project_id)
    return [item for item in notifications if can(db, user, "read", project_id, item["step"])]


@router.post("/{project_id}/steps/{step_key}/documents", status_code=201)
def add_document(
    project_id: int,
    step_key: str,
    payload: DocumentPayload,
    user: User = Depends(require_user),
    db: OrmSession = Depends(get_db),
):
    enforce(db, user, "write", project_id, step_key)

    requirement = (
        db.query(Requirement)
        .filter(Requirement.step_key == step_key, Requirement.key == payload.requirement_key)
        .first()
    )
    if requirement is None:
        # Une pièce importée depuis l'interface crée son exigence si elle n'est
        # pas encore définie (elle sera suivie par le moteur des manquants).
        requirement = Requirement(
            step_key=step_key,
            key=payload.requirement_key,
            label=(payload.label or payload.requirement_key)[:255],
            blocking=False,
        )
        db.add(requirement)
        db.flush()

    filename = payload.filename.strip()
    if not filename:
        raise HTTPException(status_code=400, detail="Nom de fichier requis")

    document = (
        db.query(Document)
        .filter(
            Document.project_id == project_id,
            Document.step_key == step_key,
            Document.requirement_key == payload.requirement_key,
        )
        .first()
    )
    now = datetime.now(timezone.utc)
    if document is None:
        document = Document(
            project_id=project_id,
            step_key=step_key,
            requirement_key=payload.requirement_key,
            filename=filename,
            status="received",
            version=1,
            uploaded_by=user.id,
        )
        db.add(document)
        db.flush()
    else:
        document.filename = filename
        document.status = "received"
        document.version += 1
        document.uploaded_by = user.id
        document.updated_at = now

    db.add(
        DocumentVersion(
            document_id=document.id,
            version=document.version,
            filename=filename,
            status="received",
            uploaded_by=user.id,
        )
    )
    db.commit()
    db.refresh(document)

    evaluate_project(db, project_id)
    return _serialize(document)


@router.delete("/{project_id}/documents/{document_id}")
def remove_document(
    project_id: int,
    document_id: int,
    user: User = Depends(require_user),
    db: OrmSession = Depends(get_db),
):
    document = (
        db.query(Document)
        .filter(Document.id == document_id, Document.project_id == project_id)
        .first()
    )
    if document is None:
        raise HTTPException(status_code=404, detail="Document introuvable")

    enforce(db, user, "write", project_id, document.step_key)

    document.status = "stale"
    document.updated_at = datetime.now(timezone.utc)
    db.add(
        DocumentVersion(
            document_id=document.id,
            version=document.version,
            filename=document.filename,
            status="stale",
            uploaded_by=user.id,
        )
    )
    db.commit()

    evaluate_project(db, project_id)
    return _serialize(document)


@router.post("/{project_id}/documents/{document_id}/validate")
def validate_document(
    project_id: int,
    document_id: int,
    user: User = Depends(require_user),
    db: OrmSession = Depends(get_db),
):
    document = (
        db.query(Document)
        .filter(Document.id == document_id, Document.project_id == project_id)
        .first()
    )
    if document is None:
        raise HTTPException(status_code=404, detail="Document introuvable")

    # Seul un humain habilité (droit d'écriture sur l'étape) valide.
    enforce(db, user, "write", project_id, document.step_key)

    document.status = "validated"
    document.updated_at = datetime.now(timezone.utc)
    db.add(
        DocumentVersion(
            document_id=document.id,
            version=document.version,
            filename=document.filename,
            status="validated",
            uploaded_by=user.id,
        )
    )
    db.commit()

    evaluate_project(db, project_id)
    return _serialize(document)
