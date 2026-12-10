"""Ressources CNER et import des recueils de trafic (phase 8)."""
import os

os.environ["CIVEX_DATABASE_URL"] = "postgresql+psycopg2://postgres@127.0.0.1:5432/civex_test"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from backend.app.db import get_session_factory, reset_engine  # noqa: E402
from backend.app.main import app  # noqa: E402
from backend.app.models import TrafficRecord  # noqa: E402
from backend.app.seed import seed  # noqa: E402

PASSWORDS = {
    "cdp": ("cdp@civex.ma", "CdpPass123!"),
    "technicien": ("technicien@civex.ma", "TechPass123!"),
}

CSV = """year,road,section,tmg
2024,RN12,PK12+000-PK15+000,8500
2024,RN13,PK0+000-PK8+000,6200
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
def clean_traffic():
    db = get_session_factory()()
    try:
        db.query(TrafficRecord).delete()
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


def upload(client: TestClient, text: str):
    return client.post(
        "/api/cner/traffic/import",
        files={"file": ("trafic_2024.csv", text.encode("utf-8"), "text/csv")},
    )


def test_resources_are_exposed(client):
    login(client, "cdp")
    body = client.get("/api/cner/resources").json()
    urls = [item["url"] for item in body["resources"]]
    assert any("cner.ma" in url for url in urls)
    assert "API publique" in body["note"]


def test_import_traffic(client):
    login(client, "cdp")
    response = upload(client, CSV)
    assert response.status_code == 201, response.text
    assert response.json() == {"imported": 2, "updated": 0, "total": 2}

    rows = client.get("/api/cner/traffic").json()
    assert len(rows) == 2
    assert {row["road"] for row in rows} == {"RN12", "RN13"}
    assert rows[0]["tmg"] in (8500, 6200)


def test_reimport_updates_existing(client):
    login(client, "cdp")
    upload(client, CSV)
    updated_csv = CSV.replace("8500", "9100")
    response = upload(client, updated_csv)
    assert response.json() == {"imported": 0, "updated": 2, "total": 2}
    rows = client.get("/api/cner/traffic").json()
    rn12 = next(row for row in rows if row["road"] == "RN12")
    assert rn12["tmg"] == 9100


def test_invalid_row_is_rejected(client):
    login(client, "cdp")
    bad = "year,road,section,tmg\n2024,RN12,PK1,abc\n"
    response = upload(client, bad)
    assert response.status_code == 400
    assert "Ligne 2" in response.json()["detail"]


def test_technician_cannot_import(client):
    login(client, "technicien")
    assert upload(client, CSV).status_code == 403
