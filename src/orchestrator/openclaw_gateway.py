"""
Pont optionnel vers OpenClaw Gateway
OpenClaw sert d'orchestrateur local pour l'assistant AI
"""
from __future__ import annotations

import json
import logging
import urllib.request
import urllib.error
from typing import Any

logger = logging.getLogger(__name__)


class OpenClawGateway:
    """Pont minimal vers OpenClaw Gateway (optionnel)"""

    def __init__(self, base_url: str = "http://localhost:3457"):
        self.base_url = base_url.rstrip("/")

    def _request(self, method: str, path: str, body: dict | None = None) -> dict:
        url = f"{self.base_url}{path}"
        data = json.dumps(body or {}, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            logger.error("OpenClaw Gateway indisponible: %s", exc)
            return {"success": False, "error": str(exc)}

    def status(self) -> dict:
        return self._request("GET", "/status")

    def send_message(self, message: str, channel: str = "cli") -> dict:
        return self._request("POST", "/chat", {"message": message, "channel": channel})

    def list_skills(self) -> dict:
        return self._request("GET", "/skills")

    def invoke_skill(self, skill: str, input: dict) -> dict:
        return self._request("POST", f"/skills/{skill}", input)


if __name__ == "__main__":
    gw = OpenClawGateway()
    print(gw.status())