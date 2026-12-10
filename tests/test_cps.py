"""Génération locale d'un CPS et indexation RAG (démonstration)."""
import os

os.environ["CIVEX_DATABASE_URL"] = "postgresql+psycopg2://postgres@127.0.0.1:5432/civex_test"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from backend.app.db import get_session_factory, reset_engine  # noqa: E402
from backend.app.main import app  # noqa: E402
from backend.app.models import Project, RagChunk, RagSource  # noqa: E402
from backend.app.seed import seed  # noqa: E402

PASSWORDS = {
    "cdp": ("cdp@civex.ma", "CdpPass123!"),
    "technicien": ("technicien@civex.ma", "TechPass123!"),
}


@pytest.fixture(scope="module", autouse=True)
def prepared_db():
    reset_engine()
    try:
        seed()
    except SystemExit as exc:
        pytest.skip(f"PostgreSQL indisponible : {exc}")
    yield


@pytest.fixture(autouse=True)
def clean_rag(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    db = get_session_factory()()
    try:
        db.query(RagChunk).delete()
        db.query(RagSource).delete()
        db.commit()
    finally:
        db.close()
    yield


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def login(client: TestClient, role: str) -> TestClient:
    email, password = PASSWORDS[role]
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    return client


def rn12_id() -> int:
    db = get_session_factory()()
    try:
        return db.query(Project).filter(Project.name == "RN12 Test").first().id
    finally:
        db.close()


def generate(client: TestClient):
    return client.post(
        f"/api/projects/{rn12_id()}/cps/generate",
        json={
            "maitre_ouvrage": "Direction Provinciale de l'Équipement de Sidi Ifni",
            "reference": "CPS/RN12/2026/DEMO",
            "budget": 12500000,
            "delai_jours": 120,
        },
    )


def test_generate_full_cps(client):
    login(client, "cdp")
    response = generate(client)
    assert response.status_code == 200, response.text
    body = response.json()

    assert body["articles"] >= 20
    assert body["filename"].endswith(".txt")
    assert "Article 1 — Objet du marché" in body["content"]
    assert "Article 23 — Dispositions finales" in body["content"]
    assert "120 jours calendaires" in body["content"]
    assert len(body["content"]) > 5000
    assert "valider" in body["warning"].lower()


def test_generated_cps_is_indexed_for_the_assistant(client):
    login(client, "cdp")
    generate(client)

    response = client.post(
        "/api/rag/ask",
        json={"question": "Quel est le délai d'exécution des travaux ?", "project_id": rn12_id()},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["mode"] == "extractive"
    titles = [source["title"] for source in body["sources"]]
    assert any("CPS généré" in title for title in titles)
    assert any("120" in source["excerpt"] or "120" in source["excerpt"] for source in body["sources"])


def test_generate_forbidden_for_technician(client):
    login(client, "technicien")
    assert generate(client).status_code == 403
