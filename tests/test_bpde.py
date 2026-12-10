"""Comparaison BPDE ↔ offre sur l'étape appel d'offres (phase 5)."""
import os
from pathlib import Path

os.environ["CIVEX_DATABASE_URL"] = "postgresql+psycopg2://postgres@127.0.0.1:5432/civex_test"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from backend.app.db import get_session_factory, reset_engine  # noqa: E402
from backend.app.main import app  # noqa: E402
from backend.app.models import Project  # noqa: E402
from backend.app.seed import seed  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BPDE_FILE = ROOT / "data" / "bpde_exemple.xlsx"
OFFER_FILE = ROOT / "data" / "offre_exemple.xlsx"
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

PASSWORDS = {
    "service_marche": ("marches@civex.ma", "MarchePass123!"),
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


def compare(client: TestClient):
    return client.post(
        f"/api/projects/{rn12_id()}/steps/appel_d_offres/bpde/compare",
        files={
            "bpde": ("bpde_exemple.xlsx", BPDE_FILE.read_bytes(), XLSX),
            "offer": ("offre_exemple.xlsx", OFFER_FILE.read_bytes(), XLSX),
        },
        data={"offer_label": "Entreprise exemple"},
    )


def test_compare_bpde_produces_verified_report(client):
    login(client, "service_marche")
    response = compare(client)
    assert response.status_code == 201, response.text
    body = response.json()

    summary = body["summary"]
    # Valeurs vérifiées à la main sur data/bpde_exemple.xlsx et offre_exemple.xlsx.
    assert summary["total_estime"] == 171850.0
    assert summary["total_propose"] == 174990.0
    assert summary["total_recalcule"] == 175190.0
    assert summary["erreurs_calcul"] == 1
    assert summary["ecarts_quantite"] == 1
    assert summary["ecarts_prix_unitaire"] == 1
    assert summary["lignes_supplementaires"] == 1
    assert summary["total_lignes"] == 7

    assert len(body["lines"]) == 7
    line_12 = next(line for line in body["lines"] if line["numero"] == "1.2")
    assert line_12["statut"] == "ERREUR_CALCUL"
    assert line_12["mt_propose"] == 22000.0
    assert line_12["mt_recalcule"] == 22200.0
    assert line_12["erreur_arithmetique"] is True

    extra = [line for line in body["lines"] if line["statut"] == "LIGNE_SUPPLEMENTAIRE"]
    assert len(extra) == 1
    assert extra[0]["numero"] == "3.2"

    report = client.get(f"/api/projects/{rn12_id()}/bpde/report/{body['report_filename']}")
    assert report.status_code == 200
    assert report.headers["content-type"].startswith(XLSX)
    assert len(report.content) > 0


def test_compare_forbidden_for_technician(client):
    login(client, "technicien")
    assert compare(client).status_code == 403


def test_report_filename_is_validated(client):
    login(client, "service_marche")
    response = client.get(f"/api/projects/{rn12_id()}/bpde/report/..%2F..%2Fsecret.xlsx")
    assert response.status_code in (400, 404)
