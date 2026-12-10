"""Import et analyse du tracé : LandXML, DXF, KML (phase 4)."""
import io
import os

os.environ["CIVEX_DATABASE_URL"] = "postgresql+psycopg2://postgres@127.0.0.1:5432/civex_test"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from pyproj import Transformer  # noqa: E402

from backend.app.db import get_session_factory, reset_engine  # noqa: E402
from backend.app.main import app  # noqa: E402
from backend.app.models import Alignment, Project  # noqa: E402
from backend.app.seed import seed  # noqa: E402

PASSWORDS = {
    "ceo": ("ceo@civex.ma", "CeoPass123!"),
    "cdp": ("cdp@civex.ma", "CdpPass123!"),
    "ingenieur": ("ingenieur@civex.ma", "IngPass123!"),
    "technicien": ("technicien@civex.ma", "TechPass123!"),
    "service_marche": ("marches@civex.ma", "MarchePass123!"),
}

# Trois points réels autour de Sidi Ifni (WGS84).
LONLAT = [(-10.150, 29.395), (-10.145, 29.400), (-10.140, 29.405)]


@pytest.fixture(scope="module", autouse=True)
def prepared_db():
    reset_engine()
    try:
        seed()
    except SystemExit as exc:
        pytest.skip(f"PostgreSQL indisponible : {exc}")
    yield


@pytest.fixture(autouse=True)
def clean_alignments():
    db = get_session_factory()()
    try:
        db.query(Alignment).delete()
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


def kml_bytes() -> bytes:
    coords = " ".join(f"{lon},{lat},250" for lon, lat in LONLAT)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2"><Document><Placemark><LineString>
<coordinates>{coords}</coordinates>
</LineString></Placemark></Document></kml>""".encode("utf-8")


def landxml_bytes() -> bytes:
    transformer = Transformer.from_crs("EPSG:4326", "EPSG:26191", always_xy=True)
    projected = [transformer.transform(lon, lat) for lon, lat in LONLAT]
    # LandXML attend (northing, easting, elevation).
    def n_e(point):
        easting, northing = point
        return f"{northing:.3f} {easting:.3f} 250.0"

    return f"""<?xml version="1.0"?>
<LandXML xmlns="http://www.landxml.org/schema/LandXML-1.2">
  <CoordinateSystem name="Merchich Lambert Zone 1" epsgCode="26191"/>
  <Alignments><Alignment name="RN12">
    <CoordGeom>
      <Line><Start>{n_e(projected[0])}</Start><End>{n_e(projected[1])}</End></Line>
      <Line><Start>{n_e(projected[1])}</Start><End>{n_e(projected[2])}</End></Line>
    </CoordGeom>
  </Alignment></Alignments>
</LandXML>""".encode("utf-8")


def dxf_bytes() -> bytes:
    import ezdxf

    document = ezdxf.new()
    modelspace = document.modelspace()
    modelspace.add_line(LONLAT[0], LONLAT[1])
    modelspace.add_line(LONLAT[1], LONLAT[2])
    stream = io.StringIO()
    document.write(stream)
    return stream.getvalue().encode("utf-8")


def test_import_kml(client):
    login(client, "cdp")
    response = client.post(
        f"/api/projects/{rn12_id()}/alignments/import",
        files={"file": ("trace.kml", kml_bytes(), "application/vnd.google-earth.kml+xml")},
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["format"] == "kml"
    assert body["point_count"] == 3
    assert body["source_crs"] == "EPSG:4326"
    assert body["length_m"] > 0
    assert body["geojson"]["geometry"]["type"] == "LineString"
    assert body["stale_steps"] == ["cubatures_metres", "estimation_devis"]


def test_import_landxml_uses_declared_crs(client):
    login(client, "cdp")
    response = client.post(
        f"/api/projects/{rn12_id()}/alignments/import",
        files={"file": ("trace.landxml", landxml_bytes(), "application/xml")},
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["format"] == "landxml"
    assert body["source_crs"] == "EPSG:26191"
    assert body["point_count"] == 3
    # Longueur proche du tracé WGS84 (tolérance de projection).
    assert 500 < body["length_m"] < 2000


def test_import_dxf_requires_crs_then_works(client):
    login(client, "cdp")
    url = f"/api/projects/{rn12_id()}/alignments/import"

    missing = client.post(files={"file": ("trace.dxf", dxf_bytes(), "image/vnd.dxf")}, url=url)
    assert missing.status_code == 400
    assert "Système de coordonnées" in missing.json()["detail"]

    provided = client.post(
        url,
        files={"file": ("trace.dxf", dxf_bytes(), "image/vnd.dxf")},
        data={"source_crs": "EPSG:4326"},
    )
    assert provided.status_code == 201, provided.text
    assert provided.json()["format"] == "dxf"
    assert provided.json()["point_count"] == 3


def test_import_increments_version_and_serves_latest(client):
    login(client, "cdp")
    url = f"/api/projects/{rn12_id()}/alignments/import"
    first = client.post(url, files={"file": ("a.kml", kml_bytes(), "application/xml")}).json()
    second = client.post(url, files={"file": ("b.kml", kml_bytes(), "application/xml")}).json()
    assert first["version"] == 1
    assert second["version"] == 2

    latest = client.get(f"/api/projects/{rn12_id()}/alignment")
    assert latest.status_code == 200
    assert latest.json()["version"] == 2


def test_export_kml_after_import(client):
    login(client, "cdp")
    client.post(
        f"/api/projects/{rn12_id()}/alignments/import",
        files={"file": ("trace.kml", kml_bytes(), "application/xml")},
    )
    response = client.get(f"/api/projects/{rn12_id()}/alignment/export.kml")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/vnd.google-earth.kml")
    assert "<LineString>" in response.text
    assert "<coordinates>" in response.text


def test_import_forbidden_for_market_service(client):
    login(client, "service_marche")
    response = client.post(
        f"/api/projects/{rn12_id()}/alignments/import",
        files={"file": ("trace.kml", kml_bytes(), "application/xml")},
    )
    assert response.status_code == 403
