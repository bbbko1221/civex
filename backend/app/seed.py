"""Crée la base, les tables et un jeu de données de démonstration.

Usage : python -m backend.app.seed
Idempotent : les comptes/projets ne sont créés qu'une fois, mais les exigences
documentaires (phase 3) sont toujours complétées si elles manquent.
"""
from __future__ import annotations

import psycopg2
from sqlalchemy.engine.url import make_url

from .db import create_all, database_url, get_session_factory
from .models import Project, ProjectMember, Requirement, Step, Task, Team, User
from .security import hash_password

STEPS = [
    ("etudes_preliminaires", 1, "Études préliminaires", "Direction"),
    ("topographie", 2, "Topographie", "Service Infra"),
    ("trace_en_plan", 3, "Tracé en plan", "Service Études"),
    ("profil_en_long", 4, "Profil en long", "Service Études"),
    ("profil_en_travers", 5, "Profil en travers", "Service Études"),
    ("cubatures_metres", 6, "Cubatures et métrés", "Service Infra"),
    ("estimation_devis", 7, "Estimation et devis", "Service Marché"),
    ("appel_d_offres", 8, "Appel d'offres", "Service Marché"),
    ("execution_suivi", 9, "Exécution et suivi", "Service Infra"),
    ("reception_cloture", 10, "Réception et clôture", "Direction"),
]

# (step_key, key, label, blocking)
REQUIREMENTS = [
    ("etudes_preliminaires", "note_cadrage", "Note de cadrage", True),
    ("etudes_preliminaires", "fiche_besoin", "Fiche de besoin", False),
    ("topographie", "leve_topo", "Levé topographique", True),
    ("topographie", "points_topo", "Points topographiques (CSV)", False),
    ("trace_en_plan", "trace_plan", "Tracé en plan (DWG/DXF)", True),
    ("profil_en_long", "profil_long", "Profil en long", True),
    ("profil_en_travers", "profil_travers", "Profil en travers", True),
    ("cubatures_metres", "metres", "Métré / cubatures", True),
    ("estimation_devis", "bpde", "BPDE estimatif", True),
    ("appel_d_offres", "dao", "Dossier d'appel d'offres", True),
    ("execution_suivi", "attachements", "Attachements", False),
    ("reception_cloture", "pv_reception", "PV de réception", True),
]

DEMO_USERS = [
    ("ceo@civex.ma", "Direction CIVEX", "ceo", "CeoPass123!"),
    ("cdp@civex.ma", "Chef de projet", "cdp", "CdpPass123!"),
    ("ingenieur@civex.ma", "Ingénieur d'études", "ingenieur", "IngPass123!"),
    ("technicien@civex.ma", "Technicien", "technicien", "TechPass123!"),
    ("marches@civex.ma", "Service des marchés", "service_marche", "MarchePass123!"),
]


def ensure_postgres_database() -> None:
    url = make_url(database_url())
    if not url.drivername.startswith("postgresql"):
        return
    dbname = url.database or "civex"
    try:
        conn = psycopg2.connect(
            host=url.host or "127.0.0.1",
            port=url.port or 5432,
            user=url.username or "postgres",
            password=url.password or "",
            dbname="postgres",
            connect_timeout=5,
        )
    except Exception as exc:  # pragma: no cover - dépend de l'environnement
        raise SystemExit(f"Connexion PostgreSQL impossible : {exc}") from exc
    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (dbname,))
            if cur.fetchone() is None:
                cur.execute(f'CREATE DATABASE "{dbname}"')
    finally:
        conn.close()


def _seed_demo_users(db) -> None:
    teams = {
        kind: Team(name=name, kind=kind)
        for kind, name in [
            ("direction", "Direction"),
            ("infra", "Service Infra"),
            ("etudes", "Service Études"),
            ("marches", "Service Marché"),
        ]
    }
    db.add_all(teams.values())
    db.flush()

    users: dict[str, User] = {}
    for email, name, role, password in DEMO_USERS:
        user = User(email=email, name=name, role=role, password_hash=hash_password(password))
        db.add(user)
        users[role] = user
    db.flush()

    project = Project(name="RN12 Test", location="Sidi Ifni", status="active")
    other = Project(name="Projet non membre", location="Ailleurs", status="active")
    db.add_all([project, other])
    db.flush()

    team_by_role = {
        "ceo": teams["direction"],
        "cdp": teams["infra"],
        "ingenieur": teams["etudes"],
        "technicien": teams["infra"],
        "service_marche": teams["marches"],
    }
    for role in ("cdp", "ingenieur", "technicien", "service_marche"):
        db.add(
            ProjectMember(
                project_id=project.id,
                user_id=users[role].id,
                team_id=team_by_role[role].id,
            )
        )

    step_rows: dict[str, Step] = {}
    for key, position, title, service in STEPS:
        step = Step(project_id=project.id, key=key, position=position, title=title, service=service)
        db.add(step)
        step_rows[key] = step
    db.flush()

    # Une tâche assignée dans les étapes « M » pour permettre l'écriture.
    db.add_all(
        [
            Task(project_id=project.id, step_id=step_rows["trace_en_plan"].id,
                 title="Définir le tracé", assignee_id=users["ingenieur"].id),
            Task(project_id=project.id, step_id=step_rows["topographie"].id,
                 title="Importer le levé", assignee_id=users["technicien"].id),
            Task(project_id=project.id, step_id=step_rows["appel_d_offres"].id,
                 title="Préparer le DAO", assignee_id=users["service_marche"].id),
        ]
    )
    db.commit()
    print("Données de démonstration créées (2 projets, 5 comptes).")


def _ensure_requirements(db) -> None:
    existing = {(row.step_key, row.key) for row in db.query(Requirement).all()}
    for step_key, key, label, blocking in REQUIREMENTS:
        if (step_key, key) not in existing:
            db.add(Requirement(step_key=step_key, key=key, label=label, blocking=blocking))


def seed() -> None:
    ensure_postgres_database()
    create_all()

    db = get_session_factory()()
    try:
        if db.query(User).filter(User.email == DEMO_USERS[0][0]).first() is None:
            _seed_demo_users(db)
        _ensure_requirements(db)
        db.commit()
        print("Exigences documentaires vérifiées.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
