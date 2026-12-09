"""
Client MCP AutoCAD - Pont vers DeepBIM-MCP-Autocad-Plugin
Communique avec le plugin AutoCAD via JSON-RPC sur TCP/HTTP
"""
from __future__ import annotations

import json
import socket
import logging
from typing import Any

logger = logging.getLogger(__name__)


class DeepBIMTCPClient:
    """Client JSON-RPC 2.0 vers DeepBIM-MCP via TCP"""

    def __init__(self, host: str = "localhost", tcp_port: int = 8180, timeout: float = 5.0):
        self.host = host
        self.tcp_port = tcp_port
        self.timeout = timeout

    def _call(self, method: str, params: dict | None = None) -> dict:
        try:
            with socket.create_connection((self.host, self.tcp_port), timeout=self.timeout) as sock:
                payload = json.dumps({
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": method,
                    "params": params or {}
                }, ensure_ascii=False) + "\n"
                sock.sendall(payload.encode("utf-8"))
                data = b""
                while b"\n" not in data:
                    chunk = sock.recv(4096)
                    if not chunk:
                        break
                    data += chunk
            return json.loads(data.decode("utf-8"))
        except Exception as exc:
            logger.error("Erreur appel DeepBIM MCP %s: %s", method, exc)
            return {"success": False, "error": str(exc)}


class DeepBIMHTTPClient:
    """Client JSON-RPC 2.0 vers DeepBIM-MCP via HTTP"""

    def __init__(self, base_url: str = "http://localhost:9180", timeout: float = 5.0):
        self.base_url = base_url.rstrip("/")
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
                self.base_url + "/mcp",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = resp.read()
            return json.loads(data.decode("utf-8"))
        except Exception as exc:
            logger.error("Erreur HTTP DeepBIM MCP %s: %s", method, exc)
            return {"success": False, "error": str(exc)}


class AutoCADMCPClient:
    """Client unifié AutoCAD MCP (TCP puis fallback HTTP)"""

    def __init__(self, tcp_host: str = "localhost", tcp_port: int = 8180, http_url: str = "http://localhost:9180"):
        self.tcp = DeepBIMTCPClient(tcp_host, tcp_port)
        self.http = DeepBIMHTTPClient(http_url)
        self._connected = False

    def connect(self) -> dict:
        try:
            result = self.tcp._call("say_hello")
            if "result" in result or "error" not in result:
                self._connected = True
                return {"success": True, "transport": "tcp", "result": result}
        except Exception:
            pass
        try:
            result = self.http._call("say_hello")
            if "result" in result or "error" not in result:
                self._connected = True
                return {"success": True, "transport": "http", "result": result}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def _call(self, method: str, params: dict | None = None) -> dict:
        if not self._connected:
            self.connect()
        result = self.tcp._call(method, params)
        if not result.get("result") and not result.get("error"):
            result = self.http._call(method, params)
        return result.get("result", result)

    def get_document_info(self) -> dict:
        return self._call("get_document_info")

    def get_layers(self) -> dict:
        return self._call("get_layers")

    def get_entities(self, layer: str | None = None) -> dict:
        params = {}
        if layer:
            params["layer"] = layer
        return self._call("get_entities", params)

    def create_line(self, start_x: float, start_y: float, start_z: float, end_x: float, end_y: float, end_z: float, layer: str = "0") -> dict:
        return self._call("create_line", {
            "startX": start_x, "startY": start_y, "startZ": start_z,
            "endX": end_x, "endY": end_y, "endZ": end_z,
            "layer": layer
        })

    def create_polyline(self, points: list[dict], closed: bool = False) -> dict:
        return self._call("create_polyline", {"points": points, "closed": closed})

    def create_circle(self, center_x: float, center_y: float, center_z: float, radius: float) -> dict:
        return self._call("create_circle", {"centerX": center_x, "centerY": center_y, "centerZ": center_z, "radius": radius})

    def create_text(self, text: str, x: float, y: float, z: float, height: float = 2.5) -> dict:
        return self._call("write_message", {"message": text, "x": x, "y": y, "z": z, "height": height})

    def send_code(self, code: str) -> dict:
        return self._call("send_code_to_autocad", {"code": code})

    def list_commands(self) -> dict:
        try:
            with open(r"C:\Users\Aiman\Desktop\pfe\src\mcp\command.json", encoding="utf-8") as f:
                return {"success": True, "commands": json.load(f)}
        except Exception as exc:
            return {"success": False, "error": str(exc)}


if __name__ == "__main__":
    client = AutoCADMCPClient()
    print(client.connect())