"""
Backend FastAPI - BTP AI Suite
API REST + WebSocket pour l'orchestration MCP
"""
import json
import logging
import os
import sqlite3
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ValidationError, field_validator

logger = logging.getLogger("civex.api")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

DB_PATH = ROOT / "data" / "btp.db"


def _load_env_file(path: Path) -> None:
    """Charge config/.env (sans écraser les variables déjà définies)."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


_load_env_file(ROOT / "config" / ".env")

# Liste blanche des outils MCP : aucun appel dynamique de méthode fourni par le client.
ALLOWED_DATA_ROOTS = tuple(
    Path(p).resolve()
    for p in os.getenv("BTP_MCP_ALLOWED_DIRS", str(ROOT / "data")).split(os.pathsep)
    if p
)


class PDFFileParams(BaseModel):
    file_path: str
    max_pages: Optional[int] = Field(default=None, ge=1, le=1000)

    @field_validator("file_path")
    @classmethod
    def _check_path(cls, value: str) -> str:
        path = Path(value)
        if not path.is_absolute():
            path = ROOT / path
        path = path.resolve()
        if path.suffix.lower() != ".pdf" or not path.is_file():
            raise ValueError("Fichier PDF introuvable")
        if not any(path.is_relative_to(root) for root in ALLOWED_DATA_ROOTS):
            raise ValueError("Chemin hors dossier autorisé")
        return str(path)


ALLOWED_MCP = {
    ("pdf", "extract_text"): PDFFileParams,
    ("pdf", "extract_tables"): PDFFileParams,
    ("pdf", "health"): None,
    ("database", "list_projects"): None,
}

@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Crée les tables si la base est joignable ; l'API reste disponible sinon.
    try:
        from .db import create_all

        create_all()
    except Exception:
        logger.exception("Initialisation des tables impossible (base indisponible)")
    yield


app = FastAPI(title="BTP AI Suite API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://localhost:3000",
        "http://localhost:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from .routes_auth import router as auth_router  # noqa: E402
from .routes_projects import router as projects_router  # noqa: E402
from .routes_workflow import router as workflow_router  # noqa: E402
from .routes_geo import router as geo_router  # noqa: E402
from .routes_bpde import router as bpde_router  # noqa: E402
from .routes_rag import router as rag_router  # noqa: E402
from .routes_rdm7 import router as rdm7_router  # noqa: E402
from .routes_cner import router as cner_router  # noqa: E402
from .routes_cps import router as cps_router  # noqa: E402

# Auth/RBAC, workflow, tracé, BPDE, RAG, RDM7, CNER, CPS.
app.include_router(auth_router)
app.include_router(projects_router)
app.include_router(workflow_router)
app.include_router(geo_router)
app.include_router(bpde_router)
app.include_router(rag_router)
app.include_router(rdm7_router)
app.include_router(cner_router)
app.include_router(cps_router)


def _get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


@app.get("/api/projects/{project_id}/map-data")
async def get_project_map_data(project_id: int):
    conn = _get_db()
    try:
        project = conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
        if not project:
            return {"success": False, "error": "Projet non trouvé"}

        topo_points = conn.execute(
            "SELECT pk, lat, lon, elev, description FROM topo_points WHERE project_id = ? ORDER BY pk ASC",
            (project_id,)
        ).fetchall()

        traces = conn.execute(
            "SELECT id, name, coordinates, style FROM traces WHERE project_id = ? ORDER BY created_at DESC",
            (project_id,)
        ).fetchall()

        features = []

        for tp in topo_points:
            features.append({
                "type": "Feature",
                "properties": {
                    "name": "PK_Marker",
                    "pk": tp["pk"],
                    "label": f"P{int(tp['pk'].split('+')[0]) - 11}",
                    "type": "pk_marker",
                    "elev": tp["elev"],
                },
                "geometry": {
                    "type": "Point",
                    "coordinates": [tp["lon"], tp["lat"], tp["elev"]]
                }
            })

        for trace in traces:
            coords = json.loads(trace["coordinates"]) if trace["coordinates"] else []
            line_coords = [[c["lon"], c["lat"], c["elev"]] for c in coords]
            features.append({
                "type": "Feature",
                "properties": {
                    "name": trace["name"],
                    "type": "route",
                    "style": trace["style"] or "stroke:#EF4444;stroke-width:4",
                },
                "geometry": {
                    "type": "LineString",
                    "coordinates": line_coords
                }
            })

        return {
            "success": True,
            "project": dict(project),
            "geojson": {
                "type": "FeatureCollection",
                "features": features
            }
        }
    finally:
        conn.close()


class MCPCommand(BaseModel):
    server: str
    method: str
    params: Optional[dict] = None


class ChatMessage(BaseModel):
    message: str
    role: str = "user"


@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


@app.post("/api/mcp/execute")
async def execute_mcp_command(command: MCPCommand):
    key = (command.server, command.method)
    if key not in ALLOWED_MCP:
        return JSONResponse(
            status_code=400,
            content={"success": False, "error": "Commande non autorisée"},
        )

    model = ALLOWED_MCP[key]
    try:
        params = model(**(command.params or {})).model_dump() if model else {}
    except ValidationError:
        # Ne pas exposer les détails de validation au client.
        return JSONResponse(status_code=400, content={"success": False, "error": "Paramètres invalides"})

    try:
        if command.server == "pdf":
            from src.mcp.pdf_mcp import PDFMCPClient

            client = PDFMCPClient()
            if key == ("pdf", "health"):
                result = client.health()
            elif key == ("pdf", "extract_text"):
                result = client.extract_text(**params)
            else:
                result = client.extract_tables(**params)
            return {"success": True, "result": result}

        from src.core.database import init_db, ProjectRepository, _connect

        init_db(DB_PATH)
        conn = _connect(DB_PATH)
        try:
            return {"success": True, "result": ProjectRepository(conn).list_all()}
        finally:
            conn.close()
    except Exception:
        # Journaliser côté serveur, mais ne jamais renvoyer str(exc) au client.
        logger.exception("Erreur interne lors de l'exécution MCP")
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": "Erreur interne du service"},
        )


@app.post("/api/chat")
async def chat(message: ChatMessage):
    if not message.message.strip():
        return JSONResponse(
            status_code=400,
            content={"success": False, "error": "Message vide"},
        )
    try:
        from src.core.assistant_answers import AssistantUnavailable, answer_message

        return {"success": True, "response": answer_message(message.message)}
    except ValueError as exc:
        return JSONResponse(status_code=400, content={"success": False, "error": str(exc)})
    except AssistantUnavailable as exc:
        return JSONResponse(status_code=503, content={"success": False, "error": str(exc)})
    except Exception:
        logger.exception("Erreur interne lors du traitement du chat")
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": "Erreur interne du service"},
        )


@app.websocket("/ws/orchestrator")
async def orchestrator_websocket(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            await websocket.send_json({
                "type": "log",
                "data": {
                    "timestamp": "2024-01-01 00:00:00",
                    "level": "info",
                    "message": f"Commande reçue: {message.get('command', 'unknown')}"
                }
            })
    except WebSocketDisconnect:
        pass


if __name__ == "__main__":
    import uvicorn

    # Écoute locale uniquement : le serveur ne doit pas être joignable depuis le réseau.
    uvicorn.run(app, host="127.0.0.1", port=8000)
