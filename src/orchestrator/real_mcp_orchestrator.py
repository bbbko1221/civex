"""
Orchestrateur central - Uni les clients MCP réels
DeepBIM-MCP AutoCAD + RevitMCPSDK + excel-mcp-server + Covadis COM + OpenClaw Gateway optionnel
"""
from __future__ import annotations

import logging
from typing import Any

from src.mcp.clients.autocad_client import AutoCADMCPClient
from src.mcp.clients.revit_client import RevitMCPClient
from src.mcp.clients.excel_client import ExcelMCPClient
from src.mcp.clients.covadis_client import CovadisMCPClient
from src.orchestrator.openclaw_gateway import OpenClawGateway

logger = logging.getLogger(__name__)


class RealMCPOrchestrator:
    """Orchestrateur MCP réel - bascule automatiquement sur stubs si indisponible"""

    def __init__(self, openclaw_url: str | None = None):
        self.autocad = AutoCADMCPClient()
        self.revit = RevitMCPClient()
        self.excel = ExcelMCPClient()
        self.covadis = CovadisMCPClient()
        self.openclaw = OpenClawGateway(openclaw_url) if openclaw_url else None

        self._status = {}

    def connect_all(self) -> dict:
        self._status = {
            "autocad": self.autocad.connect(),
            "revit": self.revit.health(),
            "covadis": self.covadis.connect(),
        }
        if self.openclaw:
            self._status["openclaw"] = self.openclaw.status()
        return self._status

    def available(self, name: str) -> bool:
        st = self._status.get(name, {})
        return bool(st.get("success"))

    # AutoCAD
    def autocad_get_document_info(self) -> dict:
        return self.autocad.get_document_info()

    def autocad_get_layers(self) -> dict:
        return self.autocad.get_layers()

    def autocad_get_entities(self, layer: str | None = None) -> dict:
        return self.autocad.get_entities(layer=layer)

    def autocad_create_line(self, start: dict, end: dict, layer: str = "0") -> dict:
        return self.autocad.create_line(
            start.get("x", 0), start.get("y", 0), start.get("z", 0),
            end.get("x", 0), end.get("y", 0), end.get("z", 0),
            layer
        )

    def autocad_create_polyline(self, points: list[dict], closed: bool = False) -> dict:
        return self.autocad.create_polyline(points, closed=closed)

    def autocad_create_circle(self, center: dict, radius: float) -> dict:
        return self.autocad.create_circle(center.get("x", 0), center.get("y", 0), center.get("z", 0), radius)

    def autocad_create_text(self, text: str, insertion: dict, height: float = 2.5) -> dict:
        return self.autocad.create_text(text, insertion.get("x", 0), insertion.get("y", 0), insertion.get("z", 0), height)

    def autocad_send_code(self, code: str) -> dict:
        return self.autocad.send_code(code)

    # Revit
    def revit_get_levels(self) -> dict:
        return self.revit.get_levels()

    def revit_get_families(self, category: str | None = None) -> dict:
        return self.revit.get_families(category=category)

    def revit_create_wall(self, start: dict, end: dict, level_name: str, wall_type: str = "Generic - 200mm", height_offset: float = 0) -> dict:
        return self.revit.create_wall(start, end, level_name, wall_type, height_offset)

    def revit_create_floor(self, boundary_points: list[dict], level_name: str, floor_type: str = "Generic - 200mm") -> dict:
        return self.revit.create_floor(boundary_points, level_name, floor_type)

    def revit_create_column(self, point: dict, level_name: str, column_type: str = "Concrete - Rectangular - 300x300", top_level: str | None = None) -> dict:
        return self.revit.create_column(point, level_name, column_type, top_level)

    def revit_create_beam(self, start: dict, end: dict, level_name: str, beam_type: str = "Concrete - Rectangular Beam", height_offset: float = 0) -> dict:
        return self.revit.create_beam(start, end, level_name, beam_type, height_offset)

    def revit_get_elements(self, category: str | None = None, level_name: str | None = None, limit: int = 100) -> dict:
        return self.revit.get_elements(category, level_name, limit)

    def revit_export_ifc(self, filepath: str) -> dict:
        return self.revit.export_ifc(filepath)

    def revit_export_dwg(self, filepath: str, version: str = "ACAD2018") -> dict:
        return self.revit.export_dwg(filepath, version)

    # Excel
    def excel_describe_sheets(self, file_path: str) -> dict:
        return self.excel.describe_sheets(file_path)

    def excel_read_sheet(self, file_path: str, sheet_name: str, range: str | None = None) -> dict:
        return self.excel.read_sheet(sheet_name, range=range, file_path=file_path)

    def excel_write_sheet(self, file_path: str, sheet_name: str, values: Any, range: str, new_sheet: bool = False) -> dict:
        return self.excel.write_to_sheet(sheet_name, values, range, new_sheet=new_sheet, file_path=file_path)

    def excel_create_table(self, file_path: str, sheet_name: str, range: str, table_name: str) -> dict:
        return self.excel.create_table(sheet_name, range, table_name, file_path=file_path)

    # Covadis
    def covadis_import_topo(self, filepath: str, format: str = "NEZC") -> dict:
        return self.covadis.importer_points_topo(filepath, format=format)

    def covadis_cubatures(self, surface_ref: str, surface_terrain: str, methode: str = "prismes") -> dict:
        return self.covadis.calculer_cubatures(surface_ref, surface_terrain, methode=methode)

    def covadis_trace_reseau(self, type_reseau: str, points: list[dict], diametre: float = 200, pente_min: float = 0.005) -> dict:
        return self.covadis.tracer_reseau(type_reseau, points, diametre=diametre, pente_min=pente_min)

    def covadis_profil_long(self, alignement_points: list[dict], echelle_h: float = 100, echelle_v: float = 10) -> dict:
        return self.covadis.generer_profil_en_long(alignement_points, echelle_h=echelle_h, echelle_v=echelle_v)

    # OpenClaw
    def openclaw_send(self, message: str, channel: str = "cli") -> dict:
        if not self.openclaw:
            return {"success": False, "error": "OpenClaw non configuré"}
        return self.openclaw.send_message(message, channel=channel)

    def openclaw_skills(self) -> dict:
        if not self.openclaw:
            return {"success": False, "error": "OpenClaw non configuré"}
        return self.openclaw.list_skills()

    def get_status(self) -> dict:
        return self._status or {"note": "connect_all() non appelé"}


def get_orchestrator(openclaw_url: str | None = None) -> RealMCPOrchestrator:
    return RealMCPOrchestrator(openclaw_url=openclaw_url)


if __name__ == "__main__":
    orch = get_orchestrator()
    print(orch.connect_all())