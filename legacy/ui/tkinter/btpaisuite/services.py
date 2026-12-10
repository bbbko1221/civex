"""
Gestion des services optionnels - MCP, Base de données, IA
Tout branchement est optionnel et activable à la demande
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class ServiceStatus(Enum):
    UNCONFIGURED = "unconfigured"
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    ERROR = "error"


@dataclass
class ServiceConfig:
    name: str
    enabled: bool = False
    status: ServiceStatus = ServiceStatus.UNCONFIGURED
    config: dict[str, Any] = field(default_factory=dict)
    last_error: str | None = None


class OptionalServices:
    """Gestionnaire central des services optionnels"""

    def __init__(self):
        self.services: dict[str, ServiceConfig] = {
            "autocad": ServiceConfig(name="AutoCAD / Civil 3D"),
            "revit": ServiceConfig(name="Revit"),
            "excel": ServiceConfig(name="Excel MCP"),
            "covadis": ServiceConfig(name="Covadis"),
            "openclaw": ServiceConfig(name="OpenClaw Gateway"),
            "database": ServiceConfig(name="Base de données"),
            "openrouter": ServiceConfig(name="OpenRouter IA"),
            "pdf": ServiceConfig(name="PDF / OCR"),
        }
        self._clients: dict[str, Any] = {}

    def get_status(self, service: str) -> ServiceConfig:
        return self.services.get(service, ServiceConfig(name=service))

    def is_enabled(self, service: str) -> bool:
        return self.services.get(service, ServiceConfig(name=service)).enabled

    def is_connected(self, service: str) -> bool:
        return self.services.get(service, ServiceConfig(name=service)).status == ServiceStatus.CONNECTED

    def enable(self, service: str, config: dict[str, Any] | None = None) -> None:
        if service not in self.services:
            logger.warning("Service inconnu: %s", service)
            return
        svc = self.services[service]
        svc.enabled = True
        svc.status = ServiceStatus.DISCONNECTED
        if config:
            svc.config.update(config)
        logger.info("Service activé: %s", service)

    def disable(self, service: str) -> None:
        if service not in self.services:
            return
        svc = self.services[service]
        svc.enabled = False
        svc.status = ServiceStatus.UNCONFIGURED
        svc.last_error = None
        if service in self._clients:
            del self._clients[service]
        logger.info("Service désactivé: %s", service)

    def connect(self, service: str) -> dict[str, Any]:
        if service not in self.services:
            return {"success": False, "error": "Service inconnu"}

        svc = self.services[service]
        if not svc.enabled:
            return {"success": False, "error": "Service non activé"}

        svc.status = ServiceStatus.CONNECTING
        svc.last_error = None

        try:
            result = self._connect_service(service)
            if result.get("success"):
                svc.status = ServiceStatus.CONNECTED
            else:
                svc.status = ServiceStatus.ERROR
                svc.last_error = result.get("error", "Erreur inconnue")
            return result
        except Exception as exc:
            svc.status = ServiceStatus.ERROR
            svc.last_error = str(exc)
            logger.error("Connexion %s échouée: %s", service, exc)
            return {"success": False, "error": str(exc)}

    def disconnect(self, service: str) -> None:
        if service not in self.services:
            return
        svc = self.services[service]
        svc.status = ServiceStatus.DISCONNECTED
        svc.last_error = None
        if service in self._clients:
            try:
                client = self._clients[service]
                if hasattr(client, "close"):
                    client.close()
            except Exception:
                pass
            del self._clients[service]
        logger.info("Service déconnecté: %s", service)

    def get_client(self, service: str) -> Any | None:
        if service not in self._clients:
            if self.is_enabled(service) and self.is_connected(service):
                self._connect_service(service)
            else:
                return None
        return self._clients.get(service)

    def _connect_service(self, service: str) -> dict[str, Any]:
        if service == "autocad":
            return self._connect_autocad()
        if service == "revit":
            return self._connect_revit()
        if service == "excel":
            return self._connect_excel()
        if service == "covadis":
            return self._connect_covadis()
        if service == "openclaw":
            return self._connect_openclaw()
        if service == "database":
            return self._connect_database()
        if service == "openrouter":
            return self._connect_openrouter()
        if service == "pdf":
            return self._connect_pdf()
        return {"success": False, "error": "Service non implémenté"}

    def _connect_autocad(self) -> dict[str, Any]:
        try:
            from src.mcp.clients.autocad_client import AutoCADMCPClient
            client = AutoCADMCPClient()
            result = client.connect()
            if result.get("success"):
                self._clients["autocad"] = client
            return result
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def _connect_revit(self) -> dict[str, Any]:
        try:
            from src.mcp.clients.revit_client import RevitMCPClient
            client = RevitMCPClient()
            result = client.health()
            if result.get("success"):
                self._clients["revit"] = client
            return result
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def _connect_excel(self) -> dict[str, Any]:
        try:
            from src.mcp.clients.excel_client import ExcelMCPClient
            client = ExcelMCPClient()
            self._clients["excel"] = client
            return {"success": True, "message": "Client Excel prêt"}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def _connect_covadis(self) -> dict[str, Any]:
        try:
            from src.mcp.clients.covadis_client import CovadisMCPClient
            client = CovadisMCPClient()
            result = client.connect()
            if result.get("success"):
                self._clients["covadis"] = client
            return result
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def _connect_openclaw(self) -> dict[str, Any]:
        try:
            from src.orchestrator.openclaw_gateway import OpenClawGateway
            url = self.services["openclaw"].config.get("url", "http://localhost:4000")
            client = OpenClawGateway(url)
            result = client.status()
            if result.get("success"):
                self._clients["openclaw"] = client
            return result
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def _connect_database(self) -> dict[str, Any]:
        try:
            from src.core.database import init_db, _connect
            db_path = self.services["database"].config.get("path", "data/btp.db")
            init_db(Path(db_path))
            conn = _connect(Path(db_path))
            self._clients["database"] = {
                "path": db_path,
                "type": "sqlite",
                "connection": conn,
            }
            return {"success": True, "message": f"Base SQLite connectée: {db_path}"}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def _connect_openrouter(self) -> dict[str, Any]:
        api_key = self.services["openrouter"].config.get("api_key")
        if not api_key:
            return {"success": False, "error": "Clé API manquante"}
        try:
            import urllib.request
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/models",
                headers={"Authorization": f"Bearer {api_key}"},
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = resp.read()
            import json
            models = json.loads(data.decode("utf-8"))
            self._clients["openrouter"] = {"api_key": api_key, "models": models.get("data", [])}
            return {"success": True, "models": len(models.get("data", []))}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def _connect_pdf(self) -> dict[str, Any]:
        try:
            from src.mcp.pdf_mcp import PDFMCPClient
            client = PDFMCPClient()
            result = client.health()
            if result.get("success"):
                self._clients["pdf"] = client
            return result
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def get_all_status(self) -> dict[str, dict[str, Any]]:
        result = {}
        for key, svc in self.services.items():
            result[key] = {
                "name": svc.name,
                "enabled": svc.enabled,
                "status": svc.status.value,
                "connected": svc.status == ServiceStatus.CONNECTED,
                "last_error": svc.last_error,
            }
        return result


# Instance globale
services = OptionalServices()
