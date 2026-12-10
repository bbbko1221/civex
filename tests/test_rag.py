"""RAG : ingestion, recherche avec sources, isolation et seuil (phase 6)."""
import os

os.environ["CIVEX_DATABASE_URL"] = "postgresql+psycopg2://postgres@127.0.0.1:5432/civex_test"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from backend.app.db import get_session_factory, reset_engine  # noqa: E402
from backend.app.main import app  # noqa: E402
from backend.app.models import Project, RagChunk, RagSource  # noqa: E402
from backend.app.rag.retrieval import rank  # noqa: E402
from backend.app.seed import seed  # noqa: E402

PASSWORDS = {
    "ceo": ("ceo@civex.ma", "CeoPass123!"),
    "cdp": ("cdp@civex.ma", "CdpPass123!"),
}

CPS_TEXT = """Article 1 Objet
Le présent cahier des prescriptions spéciales définit l'objet des travaux routiers.

Article 2 Délais
Le délai d'exécution des travaux est fixé à cent vingt jours calendaires.

Article 3 Paiement
Les paiements sont effectués mensuellement sur présentation des attachements.
"""


@pytest.fixture(scope="module", autouse=True)
def prepared_db():
    reset_engine()
    try:
        seed()
    except SystemExit as exc:
        pytest.skip(f"PostgreSQL indisponible : {exc}")
    yield


@pytest.fixture(autouse=True)
def no_llm(monkeypatch):
    """Tests déterministes et hors ligne : force le mode extractif."""
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)


@pytest.fixture(autouse=True)
def clean_rag():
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


def project_id(name: str) -> int:
    db = get_session_factory()()
    try:
        return db.query(Project).filter(Project.name == name).first().id
    finally:
        db.close()


def ingest(client: TestClient, title: str, text: str, project: int | None = None):
    data = {"title": title}
    if project is not None:
        data["project_id"] = str(project)
    return client.post(
        "/api/rag/sources",
        files={"file": (f"{title}.txt", text.encode("utf-8"), "text/plain")},
        data=data,
    )


def test_ingest_and_ask_with_sources(client):
    login(client, "cdp")
    rn12 = project_id("RN12 Test")
    ingested = ingest(client, "CPS RN12", CPS_TEXT, rn12)
    assert ingested.status_code == 201, ingested.text
    assert ingested.json()["chunks"] == 3

    response = client.post(
        "/api/rag/ask",
        json={"question": "Quel est le délai d'exécution des travaux ?", "project_id": rn12},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["mode"] == "extractive"  # aucune clé IA configurée
    assert body["sources"]
    assert body["sources"][0]["article"] == "Article 2 Délais"
    assert "cent vingt jours" in body["sources"][0]["excerpt"]
    assert body["answer"]


def test_unknown_question_returns_not_found(client):
    login(client, "cdp")
    rn12 = project_id("RN12 Test")
    ingest(client, "CPS RN12", CPS_TEXT, rn12)

    response = client.post(
        "/api/rag/ask",
        json={"question": "Quelle est la capitale du Japon ?", "project_id": rn12},
    )
    body = response.json()
    assert body["mode"] == "none"
    assert body["sources"] == []
    assert "Je ne trouve pas" in body["answer"]


def test_global_indexing_requires_ceo(client):
    login(client, "cdp")
    response = ingest(client, "Réglementation", "Article 1 Objet\nTexte global.")
    assert response.status_code == 403


def test_project_isolation(client):
    login(client, "ceo")
    other = project_id("Projet non membre")
    assert ingest(client, "CPS Projet 2", "Article 1 Objet\nContenu confidentiel du projet deux.", other).status_code == 201
    client.post("/api/auth/logout")

    login(client, "cdp")
    rn12 = project_id("RN12 Test")
    # Accès direct au projet 2 refusé.
    denied = client.post(
        "/api/rag/ask",
        json={"question": "contenu confidentiel", "project_id": other},
    )
    assert denied.status_code == 403

    # Sans project_id, la source du projet 2 n'est pas visible.
    response = client.post("/api/rag/ask", json={"question": "contenu confidentiel projet deux"})
    titles = [source["title"] for source in response.json()["sources"]]
    assert "CPS Projet 2" not in titles


def test_retrieval_accuracy_threshold():
    corpus = [
        {"source_id": 1, "title": "CPS", "article": "Article 1 Objet", "page": 1,
         "content": "Le présent cahier des prescriptions spéciales définit l'objet des travaux routiers."},
        {"source_id": 1, "title": "CPS", "article": "Article 2 Délais", "page": 1,
         "content": "Le délai d'exécution des travaux est fixé à cent vingt jours calendaires."},
        {"source_id": 1, "title": "CPS", "article": "Article 3 Paiement", "page": 1,
         "content": "Les paiements sont effectués mensuellement sur présentation des attachements."},
        {"source_id": 1, "title": "CPS", "article": "Article 4 Pénalités", "page": 1,
         "content": "En cas de retard, des pénalités journalières sont appliquées à l'entrepreneur."},
        {"source_id": 1, "title": "CPS", "article": "Article 5 Garantie", "page": 1,
         "content": "La durée de garantie est d'un an après la réception provisoire."},
    ]
    questions = [
        ("Quel est l'objet des travaux ?", "Article 1 Objet"),
        ("Quel est le délai d'exécution ?", "Article 2 Délais"),
        ("Comment sont effectués les paiements ?", "Article 3 Paiement"),
        ("Quelles sont les pénalités de retard ?", "Article 4 Pénalités"),
        ("Quelle est la durée de garantie ?", "Article 5 Garantie"),
    ]
    correct = 0
    for question, expected in questions:
        results = rank(question, corpus, top_k=1)
        if results and results[0].article == expected:
            correct += 1
    assert correct / len(questions) >= 0.8
