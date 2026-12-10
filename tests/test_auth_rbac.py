"""Authentification et contrôle d'accès serveur (phase 1).

Exécutés contre une base PostgreSQL de test (civex_test) pour rester fidèles à
la cible. Si PostgreSQL est indisponible, le module est ignoré explicitement.
"""
import os

os.environ["CIVEX_DATABASE_URL"] = "postgresql+psycopg2://postgres@127.0.0.1:5432/civex_test"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from backend.app.db import reset_engine  # noqa: E402
from backend.app.main import app  # noqa: E402
from backend.app.seed import seed  # noqa: E402

PASSWORDS = {
    "ceo": ("ceo@civex.ma", "CeoPass123!"),
    "cdp": ("cdp@civex.ma", "CdpPass123!"),
    "ingenieur": ("ingenieur@civex.ma", "IngPass123!"),
    "technicien": ("technicien@civex.ma", "TechPass123!"),
    "service_marche": ("marches@civex.ma", "MarchePass123!"),
}


@pytest.fixture(scope="module", autouse=True)
def prepared_db():
    reset_engine()
    try:
        seed()
    except SystemExit as exc:  # PostgreSQL indisponible
        pytest.skip(f"PostgreSQL indisponible : {exc}")
    yield
    reset_engine()


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def login(client: TestClient, role: str) -> TestClient:
    email, password = PASSWORDS[role]
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return client


def project_id(client: TestClient, name: str) -> int:
    projects = client.get("/api/projects").json()
    for project in projects:
        if project["name"] == name:
            return project["id"]
    raise AssertionError(f"Projet introuvable : {name}")


def test_login_unknown_and_wrong_password_share_message(client):
    unknown = client.post("/api/auth/login", json={"email": "ghost@civex.ma", "password": "x"})
    wrong = client.post("/api/auth/login", json={"email": "ceo@civex.ma", "password": "wrong"})
    assert unknown.status_code == 401 and wrong.status_code == 401
    assert unknown.json()["detail"] == wrong.json()["detail"]


def test_session_cookie_is_httponly(client):
    email, password = PASSWORDS["ceo"]
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    cookie = response.headers.get("set-cookie", "")
    assert "civex_session=" in cookie
    assert "HttpOnly" in cookie


def test_unauthenticated_is_401(client):
    assert client.get("/api/projects").status_code == 401
    assert client.get("/api/projects/1/steps/topographie").status_code == 401


def test_me_and_logout_invalidate_session(client):
    login(client, "ceo")
    assert client.get("/api/auth/me").json()["role"] == "ceo"
    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/auth/me").status_code == 401


@pytest.mark.parametrize(
    "role,step",
    [
        ("ceo", "appel_d_offres"),
        ("cdp", "appel_d_offres"),
        ("ingenieur", "trace_en_plan"),
        ("technicien", "topographie"),
        ("service_marche", "estimation_devis"),
    ],
)
def test_allowed_step_access(client, role, step):
    login(client, role)
    pid = project_id(client, "RN12 Test")
    response = client.get(f"/api/projects/{pid}/steps/{step}")
    assert response.status_code == 200, response.text
    assert response.json()["key"] == step


@pytest.mark.parametrize(
    "role,step",
    [
        ("ingenieur", "appel_d_offres"),
        ("technicien", "appel_d_offres"),
        ("technicien", "estimation_devis"),
        ("service_marche", "topographie"),
        ("service_marche", "trace_en_plan"),
    ],
)
def test_forbidden_step_access_is_403(client, role, step):
    login(client, role)
    pid = project_id(client, "RN12 Test")
    response = client.get(f"/api/projects/{pid}/steps/{step}")
    assert response.status_code == 403
    assert response.json()["detail"] == "Accès refusé"


def test_ceo_accesses_all_projects(client):
    login(client, "ceo")
    other = project_id(client, "Projet non membre")
    assert "Projet non membre" in [p["name"] for p in client.get("/api/projects").json()]
    # Autorisé : 404 seulement si l'étape n'existe pas, jamais 403.
    assert client.get(f"/api/projects/{other}/steps/topographie").status_code in (200, 404)


def test_cdp_outside_membership_is_403(client):
    login(client, "ceo")
    other = project_id(client, "Projet non membre")
    client.post("/api/auth/logout")

    login(client, "cdp")
    names = {project["name"] for project in client.get("/api/projects").json()}
    assert "Projet non membre" not in names
    assert client.get(f"/api/projects/{other}/steps/topographie").status_code == 403


def test_engineer_write_on_forbidden_step_is_403(client):
    login(client, "ingenieur")
    pid = project_id(client, "RN12 Test")
    response = client.post(
        f"/api/projects/{pid}/steps/appel_d_offres/tasks", json={"title": "Interdit"}
    )
    assert response.status_code == 403


def test_technician_write_allowed_when_task_assigned(client):
    login(client, "technicien")
    pid = project_id(client, "RN12 Test")
    response = client.post(
        f"/api/projects/{pid}/steps/topographie/tasks", json={"title": "Nouveau relevé"}
    )
    assert response.status_code == 201, response.text
    assert response.json()["step"] == "topographie"
