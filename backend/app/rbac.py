"""Contrôle d'accès basé sur les rôles (matrice validée du cahier §6).

`M` = modification, `L` = lecture seule, absence = bloqué.
La matrice fixe le maximum ; l'appartenance au projet et l'affectation des
tâches le restreignent ensuite.
"""
from __future__ import annotations

from sqlalchemy.orm import Session as OrmSession

from .models import ProjectMember, Step, Task, User

ROLES = ("ceo", "cdp", "ingenieur", "technicien", "service_marche")

STEP_KEYS = (
    "etudes_preliminaires",
    "topographie",
    "trace_en_plan",
    "profil_en_long",
    "profil_en_travers",
    "cubatures_metres",
    "estimation_devis",
    "appel_d_offres",
    "execution_suivi",
    "reception_cloture",
)

MATRIX: dict[str, dict[str, str | None]] = {
    "ceo": {key: "M" for key in STEP_KEYS},
    "cdp": {key: "M" for key in STEP_KEYS},
    "ingenieur": {
        "etudes_preliminaires": "L",
        "topographie": "L",
        "trace_en_plan": "M",
        "profil_en_long": "M",
        "profil_en_travers": "M",
        "cubatures_metres": "M",
        "estimation_devis": "L",
        "appel_d_offres": None,
        "execution_suivi": "L",
        "reception_cloture": "L",
    },
    "technicien": {
        "etudes_preliminaires": "L",
        "topographie": "M",
        "trace_en_plan": "M",
        "profil_en_long": "M",
        "profil_en_travers": "M",
        "cubatures_metres": "M",
        "estimation_devis": None,
        "appel_d_offres": None,
        "execution_suivi": "L",
        "reception_cloture": None,
    },
    "service_marche": {
        "etudes_preliminaires": "L",
        "topographie": None,
        "trace_en_plan": None,
        "profil_en_long": None,
        "profil_en_travers": None,
        "cubatures_metres": "L",
        "estimation_devis": "M",
        "appel_d_offres": "M",
        "execution_suivi": "M",
        "reception_cloture": "M",
    },
}


def matrix_permission(role: str, step_key: str) -> str | None:
    return MATRIX.get(role, {}).get(step_key)


def is_project_member(db: OrmSession, user_id: int, project_id: int) -> bool:
    return (
        db.query(ProjectMember)
        .filter(ProjectMember.project_id == project_id, ProjectMember.user_id == user_id)
        .first()
        is not None
    )


def has_assigned_task(db: OrmSession, user_id: int, project_id: int, step_key: str) -> bool:
    return (
        db.query(Task)
        .join(Step, Task.step_id == Step.id)
        .filter(
            Task.assignee_id == user_id,
            Task.project_id == project_id,
            Step.key == step_key,
        )
        .first()
        is not None
    )


def can(db: OrmSession, user: User | None, action: str, project_id: int, step_key: str) -> bool:
    """Décision d'accès unique utilisée par toutes les routes protégées."""
    if user is None or not user.is_active:
        return False
    if action not in ("read", "write"):
        return False

    # Le CEO accède à tous les projets et à toutes les étapes.
    if user.role == "ceo":
        return True

    # Tous les autres rôles sont limités aux projets dont ils sont membres.
    if not is_project_member(db, user.id, project_id):
        return False

    permission = matrix_permission(user.role, step_key)
    if permission is None:
        return False

    if action == "read":
        return permission in ("M", "L")

    # Écriture : le chef de projet agit sur ses projets ; les autres rôles
    # doivent avoir une tâche assignée dans l'étape.
    if permission != "M":
        return False
    if user.role == "cdp":
        return True
    return has_assigned_task(db, user.id, project_id, step_key)
