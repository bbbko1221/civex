"""Moteur des éléments manquants et des notifications.

Règle : une exigence est satisfaite si une pièce existe avec un statut valide.
Toute évaluation ouvre une alerte si l'exigence n'est pas satisfaite, et ferme
l'alerte dès qu'elle l'est. Aucun doublon d'alerte ouverte par exigence.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session as OrmSession

from .models import Document, Notification, Requirement

# Statuts qui satisfont une exigence.
SATISFIED_STATUSES = {"received", "in_analysis", "to_validate", "validated", "conforme"}


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _open_notification(db: OrmSession, project_id: int, requirement: Requirement) -> Notification | None:
    return (
        db.query(Notification)
        .filter(
            Notification.project_id == project_id,
            Notification.step_key == requirement.step_key,
            Notification.requirement_key == requirement.key,
            Notification.status == "open",
        )
        .first()
    )


def evaluate_project(db: OrmSession, project_id: int) -> list[dict]:
    """Réévalue toutes les exigences du projet et synchronise les alertes.

    Retourne la liste des exigences non satisfaites (éléments manquants).
    """
    requirements = db.query(Requirement).order_by(Requirement.step_key, Requirement.key).all()
    documents = {
        (doc.step_key, doc.requirement_key): doc
        for doc in db.query(Document).filter(Document.project_id == project_id).all()
    }

    missing: list[dict] = []
    for requirement in requirements:
        document = documents.get((requirement.step_key, requirement.key))
        satisfied = document is not None and document.status in SATISFIED_STATUSES
        open_alert = _open_notification(db, project_id, requirement)

        if satisfied:
            if open_alert is not None:
                open_alert.status = "closed"
                open_alert.closed_at = _now()
            continue

        if open_alert is None:
            db.add(
                Notification(
                    project_id=project_id,
                    step_key=requirement.step_key,
                    requirement_key=requirement.key,
                    reason=f"Pièce requise manquante : {requirement.label}",
                    severity="blocking" if requirement.blocking else "warning",
                    status="open",
                )
            )

        missing.append(
            {
                "step": requirement.step_key,
                "requirement": requirement.key,
                "label": requirement.label,
                "blocking": requirement.blocking,
                "severity": "blocking" if requirement.blocking else "warning",
                "document_status": document.status if document else "missing",
            }
        )

    db.commit()
    return missing


def open_notifications(db: OrmSession, project_id: int) -> list[dict]:
    rows = (
        db.query(Notification)
        .filter(Notification.project_id == project_id, Notification.status == "open")
        .order_by(Notification.step_key, Notification.requirement_key)
        .all()
    )
    return [
        {
            "id": row.id,
            "step": row.step_key,
            "requirement": row.requirement_key,
            "reason": row.reason,
            "severity": row.severity,
            "status": row.status,
            "created_at": row.created_at.isoformat() if row.created_at else None,
        }
        for row in rows
    ]
