"""
Agent Concepteur - Jalon 1
Génère des éléments CAO/BIM depuis un prompt texte via l'orchestrateur MCP
Ex: "Crée un mur de 10m entre (0,0) et (10,0) au niveau RDC"
"""
from __future__ import annotations

import json
import re
import logging
from typing import Any

logger = logging.getLogger(__name__)


class ConcepteurAgent:
    """Agent qui interprète du texte et génère des éléments CAO/BIM via MCP"""

    def __init__(self, orchestrator: Any | None = None):
        from src.orchestrator.real_mcp_orchestrator import get_orchestrator
        self.orch = orchestrator or get_orchestrator()

    def process(self, prompt: str) -> dict:
        prompt_lower = prompt.lower()

        if any(k in prompt_lower for k in ["mur", "wall"]):
            return self._create_wall_from_prompt(prompt)
        if any(k in prompt_lower for k in ["dalle", "floor", "plancher"]):
            return self._create_floor_from_prompt(prompt)
        if any(k in prompt_lower for k in ["poteau", "column"]):
            return self._create_column_from_prompt(prompt)
        if any(k in prompt_lower for k in ["poutre", "beam"]):
            return self._create_beam_from_prompt(prompt)
        if any(k in prompt_lower for k in ["ligne", "line", "tracer"]):
            return self._create_line_from_prompt(prompt)
        if any(k in prompt_lower for k in ["cercle", "circle"]):
            return self._create_circle_from_prompt(prompt)
        if any(k in prompt_lower for k in ["profil", "long", "altitude"]):
            return self._create_profile_from_prompt(prompt)
        if any(k in prompt_lower for k in ["réseau", "reseau", "canalisation"]):
            return self._create_reseau_from_prompt(prompt)

        return {
            "success": False,
            "error": "Type d'élément non reconnu. Utilisez: mur, dalle, poteau, poutre, ligne, cercle, profil, réseau."
        }

    def _parse_coords(self, text: str) -> tuple[float, float, float]:
        m = re.search(r"\(?\s*([+-]?\d+(?:\.\d+)?)\s*[,;\s]\s*([+-]?\d+(?:\.\d+)?)\s*(?:[,;\s]\s*([+-]?\d+(?:\.\d+)?))?\s*\)?", text)
        if m:
            x = float(m.group(1))
            y = float(m.group(2))
            z = float(m.group(3)) if m.group(3) else 0.0
            return x, y, z
        return 0.0, 0.0, 0.0

    def _parse_distance(self, text: str) -> float:
        m = re.search(r"(\d+(?:\.\d+)?)\s*(m|mètre|metre)", text, re.IGNORECASE)
        return float(m.group(1)) if m else 10.0

    def _create_wall_from_prompt(self, prompt: str) -> dict:
        x1, y1, z1 = self._parse_coords(prompt)
        length = self._parse_distance(prompt)
        x2, y2, z2 = x1 + length, y1, z1
        level = "RDC" if "rdc" in prompt.lower() else "Niveau 1"
        return self.orch.revit_create_wall(
            {"x": x1, "y": y1, "z": z1},
            {"x": x2, "y": y2, "z": z2},
            level_name=level
        )

    def _create_floor_from_prompt(self, prompt: str) -> dict:
        x, y, z = self._parse_coords(prompt)
        length = self._parse_distance(prompt)
        width = self._parse_distance(prompt.replace(str(length), "")) if prompt.count("m") > 1 else 5.0
        boundary = [
            {"x": x, "y": y, "z": z},
            {"x": x + length, "y": y, "z": z},
            {"x": x + length, "y": y + width, "z": z},
            {"x": x, "y": y + width, "z": z},
        ]
        level = "RDC" if "rdc" in prompt.lower() else "Niveau 1"
        return self.orch.revit_create_floor(boundary, level_name=level)

    def _create_column_from_prompt(self, prompt: str) -> dict:
        x, y, z = self._parse_coords(prompt)
        level = "RDC" if "rdc" in prompt.lower() else "Niveau 1"
        return self.orch.revit_create_column({"x": x, "y": y, "z": z}, level_name=level)

    def _create_beam_from_prompt(self, prompt: str) -> dict:
        x1, y1, z1 = self._parse_coords(prompt)
        length = self._parse_distance(prompt)
        x2, y2, z2 = x1 + length, y1, z1
        level = "RDC" if "rdc" in prompt.lower() else "Niveau 1"
        return self.orch.revit_create_beam(
            {"x": x1, "y": y1, "z": z1},
            {"x": x2, "y": y2, "z": z2},
            level_name=level
        )

    def _create_line_from_prompt(self, prompt: str) -> dict:
        coords = re.findall(r"\(?\s*([+-]?\d+(?:\.\d+)?)\s*[,;\s]\s*([+-]?\d+(?:\.\d+)?)\s*\)?", prompt)
        if len(coords) >= 2:
            start = {"x": float(coords[0][0]), "y": float(coords[0][1]), "z": 0}
            end = {"x": float(coords[1][0]), "y": float(coords[1][1]), "z": 0}
            return self.orch.autocad_create_line(start, end)
        return {"success": False, "error": "Coordonnées insuffisantes"}

    def _create_circle_from_prompt(self, prompt: str) -> dict:
        x, y, z = self._parse_coords(prompt)
        m = re.search(r"r\s*=\s*(\d+(?:\.\d+)?)", prompt, re.IGNORECASE)
        radius = float(m.group(1)) if m else 5.0
        return self.orch.autocad_create_circle({"x": x, "y": y, "z": z}, radius)

    def _create_profile_from_prompt(self, prompt: str) -> dict:
        points = []
        for m in re.finditer(r"pk\s*(\d+(?:\.\d+)?)\s*[;,]\s*(?:z\s*)?(?:tn\s*)?(\d+(?:\.\d+)?)", prompt, re.IGNORECASE):
            chainage = float(m.group(1))
            z = float(m.group(2))
            points.append({"chainage": chainage, "x": chainage, "y": z, "z_nat": z, "z_proj": z + 0.5})
        if len(points) >= 2:
            return self.orch.covadis_profil_long(points)
        return {"success": False, "error": "Points insuffisants pour profil"}

    def _create_reseau_from_prompt(self, prompt: str) -> dict:
        type_reseau = "EU"
        if "ep" in prompt.lower() or "pluvial" in prompt.lower():
            type_reseau = "EP"
        if "ea" in prompt.lower() or "eau" in prompt.lower():
            type_reseau = "EA"

        points = []
        for m in re.finditer(r"\(?\s*([+-]?\d+(?:\.\d+)?)\s*[,;\s]\s*([+-]?\d+(?:\.\d+)?)\s*\)?", prompt):
            points.append({"x": float(m.group(1)), "y": float(m.group(2)), "z": 0, "type": "regard"})
        if len(points) >= 2:
            return self.orch.covadis_trace_reseau(type_reseau, points)
        return {"success": False, "error": "Points insuffisants pour réseau"}

    def help(self) -> dict:
        return {
            "success": True,
            "examples": [
                "Crée un mur de 15m entre (0,0) et (15,0) au niveau RDC",
                "Crée une dalle de 20m x 10m en (0,0) RDC",
                "Crée un poteau en (5,5) RDC",
                "Crée une ligne de (0,0) à (50,30)",
                "Crée un cercle de rayon 3m en (10,10)",
                "Crée un profil en long: PK0 Z100, PK100 Z102, PK200 Z101",
                "Crée un réseau EU: (0,0), (50,0), (100,20)"
            ]
        }


if __name__ == "__main__":
    agent = ConcepteurAgent()
    print(agent.help())
    print(agent.process("Crée un mur de 12m entre (0,0) et (12,0) RDC"))