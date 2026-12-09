"""
Client MCP unifié pour orchestrer AutoCAD, Covadis, Revit
Interface unique pour l'agent IA
"""
from dataclasses import dataclass
from typing import Optional, Any
from pathlib import Path
import json
import logging

logger = logging.getLogger(__name__)


@dataclass
class MCPCommand:
    server: str  # "autocad", "covadis", "revit"
    method: str
    params: dict


class UnifiedMCPClient:
    """
    Client unique pour piloter tous les serveurs MCP
    Utilisé par l'agent IA pour exécuter des actions CAO/BIM
    """

    def __init__(self):
        self.servers = {}
        self._init_servers()

    def _init_servers(self):
        """Initialise les connexions aux serveurs MCP"""
        # Import paresseux pour éviter erreurs si pas installés
        try:
            from src.mcp.autocad_mcp import AutoCADMCPServer
            self.servers['autocad'] = AutoCADMCPServer()
        except Exception as e:
            logger.warning(f"AutoCAD MCP non dispo: {e}")

        try:
            from src.mcp.covadis_mcp import CovadisMCPServer
            self.servers['covadis'] = CovadisMCPServer()
        except Exception as e:
            logger.warning(f"Covadis MCP non dispo: {e}")

        try:
            from src.mcp.revit_mcp import RevitMCPServer
            self.servers['revit'] = RevitMCPServer()
        except Exception as e:
            logger.warning(f"Revit MCP non dispo: {e}")

        try:
            from src.mcp.pdf_mcp import PDFMCPClient
            self.servers['pdf'] = PDFMCPClient()
        except Exception as e:
            logger.warning(f"PDF MCP non dispo: {e}")

    def connect_all(self) -> dict:
        """Connecte tous les serveurs disponibles"""
        results = {}
        for name, server in self.servers.items():
            try:
                results[name] = server.connect()
            except Exception as e:
                results[name] = {"success": False, "error": str(e)}
        return results

    def execute(self, command: MCPCommand) -> dict:
        """Exécute une commande sur le serveur approprié"""
        server = self.servers.get(command.server)
        if not server:
            return {"success": False, "error": f"Serveur '{command.server}' non disponible"}

        method = getattr(server, command.method, None)
        if not method:
            return {"success": False, "error": f"Méthode '{command.method}' inconnue sur {command.server}"}

        try:
            return method(**command.params)
        except Exception as e:
            logger.error(f"Erreur exécution {command.server}.{command.method}: {e}")
            return {"success": False, "error": str(e)}

    # Méthodes raccourcies pour usage fréquent
    def autocad_add_line(self, start: dict, end: dict) -> dict:
        return self.execute(MCPCommand("autocad", "add_line", {"start": start, "end": end}))

    def autocad_add_polyline(self, points: list[dict], closed: bool = False) -> dict:
        return self.execute(MCPCommand("autocad", "add_polyline", {"points": points, "closed": closed}))

    def autocad_add_text(self, text: str, insertion: dict, height: float = 2.5) -> dict:
        return self.execute(MCPCommand("autocad", "add_text", {"text": text, "insertion": insertion, "height": height}))

    def covadis_import_topo(self, filepath: str) -> dict:
        return self.execute(MCPCommand("covadis", "importer_points_topo", {"filepath": filepath}))

    def covadis_trace_reseau(self, type_reseau: str, points: list[dict]) -> dict:
        return self.execute(MCPCommand("covadis", "tracer_reseau", {"type_reseau": type_reseau, "points": points}))

    def covadis_profil_long(self, points: list[dict]) -> dict:
        return self.execute(MCPCommand("covadis", "generer_profil_en_long", {"alignement_points": points}))

    def revit_create_wall(self, start: dict, end: dict, level: str, wall_type: str = "Generic - 200mm") -> dict:
        return self.execute(MCPCommand("revit", "create_wall", {"start": start, "end": end, "level_name": level, "wall_type": wall_type}))

    def revit_create_floor(self, boundary: list[dict], level: str, floor_type: str = "Generic - 200mm") -> dict:
        return self.execute(MCPCommand("revit", "create_floor", {"boundary_points": boundary, "level_name": level, "floor_type": floor_type}))

    def revit_export_ifc(self, filepath: str) -> dict:
        return self.execute(MCPCommand("revit", "export_ifc", {"filepath": filepath}))

    def pdf_extract_text(self, file_path: str, max_pages: int | None = None) -> dict:
        return self.execute(MCPCommand("pdf", "extract_text", {"file_path": file_path, "max_pages": max_pages}))

    def pdf_extract_tables(self, file_path: str, max_pages: int | None = None) -> dict:
        return self.execute(MCPCommand("pdf", "extract_tables", {"file_path": file_path, "max_pages": max_pages}))

    def get_status(self) -> dict:
        """Retourne l'état de tous les serveurs"""
        status = {}
        for name, s in self.servers.items():
            if hasattr(s, '_connected'):
                status[name] = "connected" if s._connected else "disconnected"
            elif hasattr(s, 'health'):
                try:
                    h = s.health()
                    status[name] = "connected" if h.get("success") else "disconnected"
                except Exception:
                    status[name] = "disconnected"
            else:
                status[name] = "available"
        return status

    def get_database_repositories(self, project_id: int) -> dict[str, Any] | None:
        """Retourne les repositories DB pour un projet"""
        db_client = self._clients.get("database")
        if not db_client or "connection" not in db_client:
            return None
        from src.core.database import (
            ProjectRepository, JalonsRepository, TopoRepository,
            TracesRepository, DocumentsRepository, WorkflowRepository,
            ActivitiesRepository,
        )
        conn = db_client["connection"]
        return {
            "projects": ProjectRepository(conn),
            "jalons": JalonsRepository(conn),
            "topo": TopoRepository(conn),
            "traces": TracesRepository(conn),
            "documents": DocumentsRepository(conn),
            "workflow": WorkflowRepository(conn),
            "activities": ActivitiesRepository(conn),
        }


# Fonction helper pour l'agent IA
def create_mcp_client() -> UnifiedMCPClient:
    """Factory pour créer le client MCP"""
    return UnifiedMCPClient()


if __name__ == "__main__":
    client = create_mcp_client()
    print("Serveurs disponibles:", list(client.servers.keys()))
    print("Statut:", client.get_status())