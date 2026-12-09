"""
Client MCP Revit - Pont vers RevitMCPSDK / JSON-RPC 2.0
"""
from __future__ import annotations

import json
import logging
from typing import Any

logger = logging.getLogger(__name__)


class RevitMCPClient:
    """Client JSON-RPC vers RevitMCPSDK"""

    def __init__(self, endpoint: str = "http://localhost:5000/jsonrpc", timeout: float = 10.0):
        self.endpoint = endpoint
        self.timeout = timeout

    def _call(self, method: str, params: dict | None = None) -> dict:
        try:
            import urllib.request
            payload = json.dumps({
                "jsonrpc": "2.0",
                "id": 1,
                "method": method,
                "params": params or {}
            }, ensure_ascii=False).encode("utf-8")
            req = urllib.request.Request(
                self.endpoint,
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = resp.read()
            result = json.loads(data.decode("utf-8"))
            if "error" in result:
                return {"success": False, "error": result["error"]}
            return {"success": True, "result": result.get("result")}
        except Exception as exc:
            logger.error("Erreur appel Revit MCP %s: %s", method, exc)
            return {"success": False, "error": str(exc)}

    def get_levels(self) -> dict:
        return self._call("get_levels")

    def get_families(self, category: str | None = None) -> dict:
        params = {}
        if category:
            params["category"] = category
        return self._call("get_families", params)

    def create_wall(self, start: dict, end: dict, level_name: str, wall_type: str = "Generic - 200mm", height_offset: float = 0) -> dict:
        return self._call("create_wall", {
            "start": start, "end": end, "levelName": level_name,
            "wallType": wall_type, "heightOffset": height_offset
        })

    def create_floor(self, boundary_points: list[dict], level_name: str, floor_type: str = "Generic - 200mm") -> dict:
        return self._call("create_floor", {
            "boundaryPoints": boundary_points, "levelName": level_name, "floorType": floor_type
        })

    def create_column(self, point: dict, level_name: str, column_type: str = "Concrete - Rectangular - 300x300", top_level: str | None = None) -> dict:
        params = {"point": point, "levelName": level_name, "columnType": column_type}
        if top_level:
            params["topLevel"] = top_level
        return self._call("create_column", params)

    def create_beam(self, start: dict, end: dict, level_name: str, beam_type: str = "Concrete - Rectangular Beam", height_offset: float = 0) -> dict:
        return self._call("create_beam", {
            "start": start, "end": end, "levelName": level_name,
            "beamType": beam_type, "heightOffset": height_offset
        })

    def get_elements(self, category: str | None = None, level_name: str | None = None, limit: int = 100) -> dict:
        params = {"limit": limit}
        if category:
            params["category"] = category
        if level_name:
            params["levelName"] = level_name
        return self._call("get_elements", params)

    def export_ifc(self, filepath: str) -> dict:
        return self._call("export_ifc", {"filepath": filepath})

    def export_dwg(self, filepath: str, version: str = "ACAD2018") -> dict:
        return self._call("export_dwg", {"filepath": filepath, "version": version})

    def run_pyrevit_script(self, script_path: str) -> dict:
        return self._call("run_pyrevit_script", {"scriptPath": script_path})

    def health(self) -> dict:
        return self._call("health")


if __name__ == "__main__":
    client = RevitMCPClient()
    print(client.health())