"""Tests d'intégration de l'API FastAPI (phase 0)."""
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_chat_is_honest_when_no_provider_is_configured(client, monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    r = client.post("/api/chat", json={"message": "analyse la topographie"})
    assert r.status_code == 503
    body = r.json()
    assert body["success"] is False
    assert "Non disponible" in body["error"]
    assert "Erreur" not in body.get("response", "")


def test_chat_rejects_empty_message(client):
    r = client.post("/api/chat", json={"message": "   "})
    assert r.status_code == 400
    assert r.json()["success"] is False


def test_mcp_rejects_non_allowlisted_method(client):
    r = client.post("/api/mcp/execute", json={"server": "pdf", "method": "_ensure_deps"})
    assert r.status_code == 400
    body = r.json()
    assert body["success"] is False
    assert "autoris" in body["error"]


def test_mcp_rejects_file_outside_allowed_roots(client, monkeypatch, tmp_path):
    monkeypatch.setattr(
        "src.mcp.pdf_mcp.PDFMCPClient.extract_text",
        lambda self, **kwargs: pytest.fail("le client PDF ne doit pas etre appele"),
    )
    outside = tmp_path / "hors_perimetre.pdf"
    outside.write_bytes(b"%PDF-1.4")
    r = client.post(
        "/api/mcp/execute",
        json={
            "server": "pdf",
            "method": "extract_text",
            "params": {"file_path": str(outside)},
        },
    )
    assert r.status_code == 400
    assert r.json()["success"] is False


def test_mcp_health_still_works(client):
    r = client.post("/api/mcp/execute", json={"server": "pdf", "method": "health"})
    assert r.status_code == 200
    body = r.json()
    assert body["success"] is True
    assert isinstance(body["result"]["pdfplumber_available"], bool)


def test_mcp_validation_error_is_generic(client):
    r = client.post(
        "/api/mcp/execute",
        json={"server": "pdf", "method": "extract_text", "params": {"file_path": "nope.txt"}},
    )
    assert r.status_code == 400
    body = r.json()
    assert body["success"] is False
    assert body["error"] == "Paramètres invalides"


def test_mcp_internal_error_is_not_leaked(client, monkeypatch):
    monkeypatch.setattr(
        "src.mcp.pdf_mcp.PDFMCPClient.health",
        lambda self: (_ for _ in ()).throw(RuntimeError("chemin_secret_interne")),
    )
    r = client.post("/api/mcp/execute", json={"server": "pdf", "method": "health"})
    assert r.status_code == 500
    body = r.json()
    assert body["success"] is False
    assert "chemin_secret_interne" not in body["error"]


def test_chat_internal_error_is_not_leaked(client, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "fake")
    monkeypatch.setattr(
        "src.core.assistant_answers.answer_message",
        lambda *a, **k: (_ for _ in ()).throw(RuntimeError("detail_secret_ia")),
    )
    r = client.post("/api/chat", json={"message": "bonjour"})
    assert r.status_code == 500
    body = r.json()
    assert body["success"] is False
    assert "detail_secret_ia" not in body["error"]


def test_backend_binds_loopback_only():
    from pathlib import Path

    source = (Path(__file__).resolve().parents[1] / "backend" / "app" / "main.py").read_text(encoding="utf-8")
    assert 'host="127.0.0.1"' in source
    assert "0.0.0.0" not in source
