"""
Backend FastAPI - BTP AI Suite
API REST + WebSocket pour l'orchestration MCP
"""
import sys
from pathlib import Path
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import json
import sqlite3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "btp.db"

app = FastAPI(title="BTP AI Suite API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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
    try:
        if command.server == "pdf":
            from src.mcp.pdf_mcp import PDFMCPClient
            client = PDFMCPClient()
            method = getattr(client, command.method)
            result = method(**(command.params or {}))
            return {"success": True, "result": result}
        elif command.server == "database":
            from src.core.database import init_db, ProjectRepository, _connect
            from pathlib import Path
            init_db(Path("data/btp.db"))
            conn = _connect(Path("data/btp.db"))
            if command.method == "list_projects":
                repo = ProjectRepository(conn)
                return {"success": True, "result": repo.list_all()}
            return {"success": False, "error": "Méthode non implémentée"}
        else:
            return {"success": False, "error": f"Serveur '{command.server}' non supporté"}
    except Exception as exc:
        return {"success": False, "error": str(exc)}


@app.post("/api/chat")
async def chat(message: ChatMessage):
    try:
        from src.ui.btpaisuite.services import services
        from src.ui.btpaisuite.ai_assistant import AIAssistantPage

        page = AIAssistantPage(None)
        response = page.process_message(message.message)
        return {"success": True, "response": response}
    except Exception as exc:
        return {"success": True, "response": f"Erreur: {exc}"}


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
    uvicorn.run(app, host="0.0.0.0", port=8000)
