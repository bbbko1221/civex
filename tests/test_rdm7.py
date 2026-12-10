"""Contrat RDM7 : validation, génération .POR, état honnête (phase 7)."""
import os

os.environ["CIVEX_DATABASE_URL"] = "postgresql+psycopg2://postgres@127.0.0.1:5432/civex_test"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from backend.app.db import reset_engine  # noqa: E402
from backend.app.main import app  # noqa: E402
from backend.app.seed import seed  # noqa: E402

PASSWORDS = {
    "ingenieur": ("ingenieur@civex.ma", "IngPass123!"),
    "technicien": ("technicien@civex.ma", "TechPass123!"),
}

MODEL = {
    "name": "Poutre deux appuis",
    "units": "m,kN",
    "nodes": [{"id": "n1", "x": 0, "y": 0}, {"id": "n2", "x": 4, "y": 0}],
    "bars": [{"id": "b1", "node1": "n1", "node2": "n2", "section": "S1", "material": "acier"}],
    "supports": [{"node": "n1", "kind": "appui_simple"}, {"node": "n2", "kind": "appui_simple"}],
    "loads": [{"node": "n2", "fy": -10}],
}


@pytest.fixture(scope="module", autouse=True)
def prepared_db():
    reset_engine()
    try:
        seed()
    except SystemExit as exc:
        pytest.skip(f"PostgreSQL indisponible : {exc}")
    yield


@pytest.fixture
def client(monkeypatch):
    monkeypatch.delenv("RDM7_EXE", raising=False)
    with TestClient(app) as test_client:
        yield test_client


def login(client: TestClient, role: str) -> TestClient:
    email, password = PASSWORDS[role]
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return client


def test_status_reports_unavailable(client):
    login(client, "ingenieur")
    body = client.get("/api/rdm7/status").json()
    assert body["available"] is False
    assert "non installé" in body["reason"]


def test_validate_model_summary(client):
    login(client, "ingenieur")
    response = client.post("/api/rdm7/validate", json=MODEL)
    assert response.status_code == 200, response.text
    summary = response.json()["summary"]
    assert summary["nodes"] == 2
    assert summary["bars"] == 1
    assert summary["degrees_of_freedom"] == 6


def test_validate_rejects_unknown_node(client):
    login(client, "ingenieur")
    bad = {**MODEL, "bars": [{"id": "b1", "node1": "n1", "node2": "ghost"}]}
    assert client.post("/api/rdm7/validate", json=bad).status_code == 422


def test_generate_por(client):
    login(client, "ingenieur")
    response = client.post("/api/rdm7/por", json=MODEL)
    assert response.status_code == 200, response.text
    body = response.json()
    assert "NOEUDS" in body["content"] and "BARRES" in body["content"]
    assert body["filename"].endswith(".por")
    assert "provisoire" in body["warning"].lower()


def test_run_is_unavailable(client):
    login(client, "ingenieur")
    response = client.post("/api/rdm7/run")
    assert response.status_code == 503
    assert "non installé" in response.json()["detail"]


def test_run_forbidden_for_technician(client):
    login(client, "technicien")
    assert client.post("/api/rdm7/run").status_code == 403
