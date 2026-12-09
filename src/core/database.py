"""
Base de données SQLite - Schéma BTP AI Suite
Projets, jalons, points topo, tracés, documents, workflow, activités
"""
from __future__ import annotations

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Optional
import logging

logger = logging.getLogger(__name__)

_DB_PATH = Path("data/btp.db")


def _connect(path: Path | None = None) -> sqlite3.Connection:
    db_path = path or _DB_PATH
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db(path: Path | None = None) -> None:
    conn = _connect(path)
    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                location TEXT,
                description TEXT,
                status TEXT DEFAULT 'active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS jalons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                status TEXT DEFAULT 'en_attente',
                owner TEXT,
                date TEXT,
                action_text TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS topo_points (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                pk TEXT,
                lat REAL,
                lon REAL,
                elev REAL,
                description TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS traces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                coordinates TEXT NOT NULL,
                style TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                file_type TEXT,
                file_path TEXT,
                metadata TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS workflow_steps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                step_number INTEGER NOT NULL,
                title TEXT NOT NULL,
                status TEXT DEFAULT 'non_demarre',
                owner TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
                UNIQUE(project_id, step_number)
            );

            CREATE TABLE IF NOT EXISTS activities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                time TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_jalons_project ON jalons(project_id);
            CREATE INDEX IF NOT EXISTS idx_topo_project ON topo_points(project_id);
            CREATE INDEX IF NOT EXISTS idx_traces_project ON traces(project_id);
            CREATE INDEX IF NOT EXISTS idx_documents_project ON documents(project_id);
            CREATE INDEX IF NOT EXISTS idx_workflow_project ON workflow_steps(project_id);
            CREATE INDEX IF NOT EXISTS idx_activities_project ON activities(project_id);
        """)
        conn.commit()
        logger.info("Base de données initialisée: %s", _DB_PATH)
    finally:
        conn.close()


def get_connection(path: Path | None = None) -> sqlite3.Connection:
    return _connect(path)


class ProjectRepository:
    """Accès aux données projets"""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def create(self, name: str, location: str = "", description: str = "") -> int:
        cur = self.conn.execute(
            "INSERT INTO projects (name, location, description) VALUES (?, ?, ?)",
            (name, location, description),
        )
        self.conn.commit()
        return cur.lastrowid

    def get(self, project_id: int) -> Optional[dict[str, Any]]:
        cur = self.conn.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        row = cur.fetchone()
        return dict(row) if row else None

    def list_all(self) -> list[dict[str, Any]]:
        cur = self.conn.execute("SELECT * FROM projects ORDER BY updated_at DESC")
        return [dict(row) for row in cur.fetchall()]

    def update(self, project_id: int, **kwargs) -> bool:
        if not kwargs:
            return False
        kwargs["updated_at"] = datetime.utcnow().isoformat()
        set_clause = ", ".join(f"{k} = ?" for k in kwargs.keys())
        values = list(kwargs.values()) + [project_id]
        cur = self.conn.execute(f"UPDATE projects SET {set_clause} WHERE id = ?", values)
        self.conn.commit()
        return cur.rowcount > 0

    def delete(self, project_id: int) -> bool:
        cur = self.conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        self.conn.commit()
        return cur.rowcount > 0


class JalonsRepository:
    """Accès aux jalons"""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def list_by_project(self, project_id: int) -> list[dict[str, Any]]:
        cur = self.conn.execute(
            "SELECT * FROM jalons WHERE project_id = ? ORDER BY created_at ASC",
            (project_id,),
        )
        return [dict(row) for row in cur.fetchall()]

    def create(self, project_id: int, name: str, status: str = "en_attente", owner: str = "", date: str = "", action_text: str = "") -> int:
        cur = self.conn.execute(
            "INSERT INTO jalons (project_id, name, status, owner, date, action_text) VALUES (?, ?, ?, ?, ?, ?)",
            (project_id, name, status, owner, date, action_text),
        )
        self.conn.commit()
        return cur.lastrowid

    def update_status(self, jalon_id: int, status: str) -> bool:
        cur = self.conn.execute(
            "UPDATE jalons SET status = ?, updated_at = ? WHERE id = ?",
            (status, datetime.utcnow().isoformat(), jalon_id),
        )
        self.conn.commit()
        return cur.rowcount > 0


class TopoRepository:
    """Accès aux points topographiques"""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def list_by_project(self, project_id: int) -> list[dict[str, Any]]:
        cur = self.conn.execute(
            "SELECT * FROM topo_points WHERE project_id = ? ORDER BY pk ASC",
            (project_id,),
        )
        return [dict(row) for row in cur.fetchall()]

    def bulk_create(self, project_id: int, points: list[dict[str, Any]]) -> int:
        count = 0
        for p in points:
            self.conn.execute(
                "INSERT INTO topo_points (project_id, pk, lat, lon, elev, description) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    project_id,
                    p.get("pk"),
                    p.get("lat"),
                    p.get("lon"),
                    p.get("elev"),
                    p.get("description"),
                ),
            )
            count += 1
        self.conn.commit()
        return count


class TracesRepository:
    """Accès aux tracés"""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def list_by_project(self, project_id: int) -> list[dict[str, Any]]:
        cur = self.conn.execute(
            "SELECT * FROM traces WHERE project_id = ? ORDER BY created_at DESC",
            (project_id,),
        )
        rows = [dict(row) for row in cur.fetchall()]
        for row in rows:
            row["coordinates"] = json.loads(row["coordinates"]) if row.get("coordinates") else []
        return rows

    def create(self, project_id: int, name: str, coordinates: list[dict[str, Any]], style: str = "") -> int:
        cur = self.conn.execute(
            "INSERT INTO traces (project_id, name, coordinates, style) VALUES (?, ?, ?, ?)",
            (project_id, name, json.dumps(coordinates), style),
        )
        self.conn.commit()
        return cur.lastrowid


class DocumentsRepository:
    """Accès aux documents"""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def list_by_project(self, project_id: int) -> list[dict[str, Any]]:
        cur = self.conn.execute(
            "SELECT * FROM documents WHERE project_id = ? ORDER BY created_at DESC",
            (project_id,),
        )
        return [dict(row) for row in cur.fetchall()]

    def create(self, project_id: int, filename: str, file_type: str = "", file_path: str = "", metadata: dict | None = None) -> int:
        cur = self.conn.execute(
            "INSERT INTO documents (project_id, filename, file_type, file_path, metadata) VALUES (?, ?, ?, ?, ?)",
            (project_id, filename, file_type, file_path, json.dumps(metadata or {})),
        )
        self.conn.commit()
        return cur.lastrowid


class WorkflowRepository:
    """Accès aux étapes du workflow"""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def list_by_project(self, project_id: int) -> list[dict[str, Any]]:
        cur = self.conn.execute(
            "SELECT * FROM workflow_steps WHERE project_id = ? ORDER BY step_number ASC",
            (project_id,),
        )
        return [dict(row) for row in cur.fetchall()]

    def upsert(self, project_id: int, step_number: int, title: str, status: str = "non_demarre", owner: str = "") -> dict[str, Any]:
        cur = self.conn.execute(
            """
            INSERT INTO workflow_steps (project_id, step_number, title, status, owner)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(project_id, step_number) DO UPDATE SET
                title = excluded.title,
                status = excluded.status,
                owner = excluded.owner,
                updated_at = CURRENT_TIMESTAMP
            """,
            (project_id, step_number, title, status, owner),
        )
        self.conn.commit()
        cur = self.conn.execute("SELECT * FROM workflow_steps WHERE project_id = ? AND step_number = ?", (project_id, step_number))
        row = cur.fetchone()
        return dict(row) if row else {}

    def update_status(self, project_id: int, step_number: int, status: str) -> bool:
        cur = self.conn.execute(
            "UPDATE workflow_steps SET status = ?, updated_at = ? WHERE project_id = ? AND step_number = ?",
            (status, datetime.utcnow().isoformat(), project_id, step_number),
        )
        self.conn.commit()
        return cur.rowcount > 0


class ActivitiesRepository:
    """Accès aux activités récentes"""

    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn

    def list_by_project(self, project_id: int, limit: int = 50) -> list[dict[str, Any]]:
        cur = self.conn.execute(
            "SELECT * FROM activities WHERE project_id = ? ORDER BY created_at DESC LIMIT ?",
            (project_id, limit),
        )
        return [dict(row) for row in cur.fetchall()]

    def add(self, project_id: int, text: str, time: str = "") -> int:
        if not time:
            time = datetime.utcnow().strftime("%H:%M")
        cur = self.conn.execute(
            "INSERT INTO activities (project_id, time, text) VALUES (?, ?, ?)",
            (project_id, time, text),
        )
        self.conn.commit()
        return cur.lastrowid
