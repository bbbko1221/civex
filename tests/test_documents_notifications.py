"""Workflow, documents, éléments manquants et notifications (phase 3).

Acceptation : une pièce retirée crée une alerte ; ajoutée, elle la ferme.
Base PostgreSQL de test dédiée (civex_test).
"""
import os

os.environ["CIVEX_DATABASE_URL"] = "postgresql+psycopg2://postgres@127.0.0.1:5432/civex_test"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from backend.app.db import get_session_factory, reset_engine  # noqa: E402
from backend.app.main import app  # noqa: E402
from backend.app.models import Document, Notification, Project, Requirement  # noqa: E402
from backend.app.seed import REQUIREMENTS, seed  # noqa: E402

SEEDED_REQUIREMENT_KEYS = {key for _, key, _, _ in REQUIREMENTS}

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
    except SystemExit as exc:
        pytest.skip(f"PostgreSQL indisponible : {exc}")
    yield


@pytest.fixture(autouse=True)
def clean_state():
    """Repart d'un état vide pour les pièces et alertes du projet de test."""
    db = get_session_factory()()
    try:
        db.query(Notification).delete()
        db.query(Document).delete()
        # Retire les exigences créées dynamiquement par un import de test.
        db.query(Requirement).filter(
            ~Requirement.key.in_(SEEDED_REQUIREMENT_KEYS)
        ).delete(synchronize_session=False)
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


def missing_keys(client: TestClient) -> set[tuple[str, str]]:
    payload = client.get(f"/api/projects/{rn12_id()}/missing").json()
    return {(item["step"], item["requirement"]) for item in payload}


def open_alerts(client: TestClient) -> list[dict]:
    return client.get(f"/api/projects/{rn12_id()}/notifications").json()


def test_missing_piece_creates_open_alert(client):
    login(client, "cdp")
    assert ("topographie", "leve_topo") in missing_keys(client)

    alerts = open_alerts(client)
    matching = [a for a in alerts if a["requirement"] == "leve_topo"]
    assert len(matching) == 1
    assert matching[0]["severity"] == "blocking"
    assert matching[0]["status"] == "open"


def test_adding_piece_closes_alert(client):
    login(client, "cdp")
    rn12 = rn12_id()
    # Ouvre d'abord l'alerte.
    assert ("topographie", "leve_topo") in missing_keys(client)

    response = client.post(
        f"/api/projects/{rn12}/steps/topographie/documents",
        json={"requirement_key": "leve_topo", "filename": "leve_topo.dxf"},
    )
    assert response.status_code == 201, response.text
    assert response.json()["status"] == "received"

    assert ("topographie", "leve_topo") not in missing_keys(client)
    alerts = [a for a in open_alerts(client) if a["requirement"] == "leve_topo"]
    assert alerts == []


def test_removing_piece_reopens_alert(client):
    login(client, "cdp")
    rn12 = rn12_id()
    created = client.post(
        f"/api/projects/{rn12}/steps/topographie/documents",
        json={"requirement_key": "leve_topo", "filename": "leve_topo.dxf"},
    ).json()

    response = client.delete(f"/api/projects/{rn12}/documents/{created['id']}")
    assert response.status_code == 200, response.text
    assert response.json()["status"] == "stale"

    assert ("topographie", "leve_topo") in missing_keys(client)
    alerts = [a for a in open_alerts(client) if a["requirement"] == "leve_topo"]
    assert len(alerts) == 1
    assert alerts[0]["status"] == "open"


def test_evaluation_does_not_duplicate_alerts(client):
    login(client, "cdp")
    # Deux évaluations successives.
    missing_keys(client)
    missing_keys(client)
    alerts = [a for a in open_alerts(client) if a["requirement"] == "leve_topo"]
    assert len(alerts) == 1


def test_readding_increments_version(client):
    login(client, "cdp")
    rn12 = rn12_id()
    first = client.post(
        f"/api/projects/{rn12}/steps/topographie/documents",
        json={"requirement_key": "leve_topo", "filename": "v1.dxf"},
    ).json()
    assert first["version"] == 1

    client.delete(f"/api/projects/{rn12}/documents/{first['id']}")

    second = client.post(
        f"/api/projects/{rn12}/steps/topographie/documents",
        json={"requirement_key": "leve_topo", "filename": "v2.dxf"},
    ).json()
    assert second["version"] == 2
    assert second["status"] == "received"


def test_validation_requires_write_permission(client):
    login(client, "cdp")
    rn12 = rn12_id()
    created = client.post(
        f"/api/projects/{rn12}/steps/topographie/documents",
        json={"requirement_key": "leve_topo", "filename": "leve.dxf"},
    ).json()
    validated = client.post(f"/api/projects/{rn12}/documents/{created['id']}/validate")
    assert validated.status_code == 200, validated.text
    assert validated.json()["status"] == "validated"


def test_forbidden_document_write_is_403(client):
    login(client, "technicien")
    rn12 = rn12_id()
    # Le technicien n'a pas accès à l'étape appel d'offres.
    response = client.post(
        f"/api/projects/{rn12}/steps/appel_d_offres/documents",
        json={"requirement_key": "dao", "filename": "dao.pdf"},
    )
    assert response.status_code == 403


def test_import_with_new_requirement_key_creates_it(client):
    login(client, "cdp")
    rn12 = rn12_id()
    response = client.post(
        f"/api/projects/{rn12}/steps/topographie/documents",
        json={"requirement_key": "custom_doc", "filename": "custom.pdf", "label": "Pièce personnalisée"},
    )
    assert response.status_code == 201, response.text
    assert response.json()["requirement"] == "custom_doc"
    assert response.json()["status"] == "received"


def test_technician_can_add_on_assigned_step(client):
    login(client, "technicien")
    rn12 = rn12_id()
    response = client.post(
        f"/api/projects/{rn12}/steps/topographie/documents",
        json={"requirement_key": "leve_topo", "filename": "leve_tech.dxf"},
    )
    assert response.status_code == 201, response.text
