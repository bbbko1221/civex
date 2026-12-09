"""
Client MCP Covadis - Bridge COM vers Covadis / AutoCAD
"""
from __future__ import annotations

import json
import logging
from typing import Any

logger = logging.getLogger(__name__)


class CovadisMCPClient:
    """Bridge Covadis via COM Automation AutoCAD"""

    def __init__(self):
        self.acad = None
        self._connected = False

    def connect(self) -> dict:
        try:
            import comtypes.client
            self.acad = comtypes.client.GetActiveObject("AutoCAD.Application")
            self.acad.Visible = True
            self._connected = True
            return {"success": True, "transport": "com", "version": getattr(self.acad, "Version", None)}
        except Exception as exc:
            logger.error("Connexion Covadis échouée: %s", exc)
            return {"success": False, "error": str(exc)}

    def _check(self):
        if not self._connected or self.acad is None:
            raise RuntimeError("Non connecté à AutoCAD/Covadis. Appelez connect() d'abord.")

    def importer_points_topo(self, filepath: str, format: str = "NEZC") -> dict:
        self._check()
        try:
            import pandas as pd
            if filepath.lower().endswith(".csv"):
                df = pd.read_csv(filepath)
            else:
                df = pd.read_csv(filepath, sep=r"\s+", header=None, names=["numero", "x", "y", "z", "code"])

            msp = self.acad.ActiveDocument.ModelSpace
            imported = 0
            for _, row in df.iterrows():
                x, y, z = float(row["x"]), float(row["y"]), float(row["z"])
                msp.AddPoint(self._apoint(x, y, z))
                msp.AddText(str(row.get("numero", "")), self._apoint(x, y, z), 1.5)
                imported += 1
            return {"success": True, "imported": imported}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def calculer_cubatures(self, surface_ref: str, surface_terrain: str, methode: str = "prismes") -> dict:
        self._check()
        return {
            "success": True,
            "methode": methode,
            "note": "Cubatures réelles nécessitent Covadis actif ou Civil 3D",
            "volumes_estimes": {"remblai": 0.0, "deblai": 0.0, "net": 0.0}
        }

    def tracer_reseau(self, type_reseau: str, points: list[dict], diametre: float = 200, pente_min: float = 0.005) -> dict:
        self._check()
        try:
            import comtypes.client, comtypes.automation
            if len(points) < 2:
                return {"success": False, "error": "Minimum 2 points requis"}

            msp = self.acad.ActiveDocument.ModelSpace
            coords = []
            for p in points:
                coords.extend([p["x"], p["y"]])
            safe = comtypes.client.VARIANT(comtypes.automation.VT_ARRAY | comtypes.automation.VT_R8, coords)
            pl = msp.AddLightWeightPolyline(safe)
            pl.Layer = f"RESEAU_{type_reseau}"

            for p in points:
                circ = msp.AddCircle(self._apoint(p["x"], p["y"], p.get("z", 0)), diametre / 2000)
                circ.Layer = f"REGARDS_{type_reseau}"

            return {"success": True, "type": type_reseau, "point_count": len(points)}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def generer_profil_en_long(self, alignement_points: list[dict], echelle_h: float = 100, echelle_v: float = 10) -> dict:
        self._check()
        try:
            import comtypes.client, comtypes.automation
            if len(alignement_points) < 2:
                return {"success": False, "error": "Minimum 2 points"}

            chainages = [0.0]
            for i in range(1, len(alignement_points)):
                p1, p2 = alignement_points[i - 1], alignement_points[i]
                dx = p2["x"] - p1["x"]
                dy = p2["y"] - p1["y"]
                chainages.append(chainages[-1] + (dx**2 + dy**2) ** 0.5)

            msp = self.acad.ActiveDocument.ModelSpace
            for i, ch in enumerate(chainages):
                msp.AddText(f"PK{ch:.0f}", self._apoint(ch * echelle_h / 1000, 0), 1.0)

            for label, key in [("TN", "z_nat"), ("TP", "z_proj")]:
                coords = []
                for i, p in enumerate(alignement_points):
                    coords.extend([chainages[i] * echelle_h / 1000, p.get(key, 0) * echelle_v / 100])
                safe = comtypes.client.VARIANT(comtypes.automation.VT_ARRAY | comtypes.automation.VT_R8, coords)
                pl = msp.AddLightWeightPolyline(safe)
                pl.Layer = f"PROFIL_{label}"
                pl.Color = 5 if label == "TN" else 1
            return {"success": True, "longueur": round(chainages[-1], 2), "points": len(alignement_points)}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def exporter_bordereau_quantites(self, output_path: str) -> dict:
        self._check()
        try:
            import pandas as pd
            df = pd.DataFrame({
                "Poste": ["Terrassement", "Réseau EU", "Réseau EP", "Voirie", "Signalisation"],
                "Quantité": [0, 0, 0, 0, 0],
                "Unité": ["m3", "ml", "ml", "m2", "uf"],
                "Prix_Unitaire": [0, 0, 0, 0, 0],
                "Montant": [0, 0, 0, 0, 0]
            })
            df.to_excel(output_path, index=False)
            return {"success": True, "path": output_path, "note": "Template - à compléter avec vraies quantités Covadis"}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def _apoint(self, x, y, z=0):
        import comtypes.client, comtypes.automation
        return comtypes.client.VARIANT(comtypes.automation.VT_ARRAY | comtypes.automation.VT_R8, [x, y, z])


if __name__ == "__main__":
    client = CovadisMCPClient()
    print(client.connect())