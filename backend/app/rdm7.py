"""Contrat RDM7 : validation de modèle, aperçu et génération d'un fichier .POR.

LIMITE : l'exécution réelle (ouverture de RDM7, calcul, export) nécessite le
logiciel Windows de Yves Debard, absent de cet environnement. Les fonctions
`check_availability` et `run` renvoient donc un état explicite « Non disponible »
au lieu de simuler un résultat.

Le format .POR produit ici est **provisoire** : il doit être confronté à un
.POR généré par la version installée avant tout usage en production.
"""
from __future__ import annotations

import os
from pathlib import Path

from pydantic import BaseModel, Field, model_validator


class RdmNode(BaseModel):
    id: str
    x: float
    y: float


class RdmBar(BaseModel):
    id: str
    node1: str
    node2: str
    section: str | None = None
    material: str | None = None


class RdmSupport(BaseModel):
    node: str
    kind: str = "appui_simple"


class RdmLoad(BaseModel):
    node: str | None = None
    bar: str | None = None
    fx: float = 0.0
    fy: float = 0.0
    mz: float = 0.0


class RdmModel(BaseModel):
    name: str = "Modèle"
    units: str = "m,kN"
    nodes: list[RdmNode] = Field(min_length=2)
    bars: list[RdmBar] = Field(min_length=1)
    supports: list[RdmSupport] = []
    loads: list[RdmLoad] = []

    @model_validator(mode="after")
    def check_references(self):
        node_ids = {node.id for node in self.nodes}
        if len(node_ids) != len(self.nodes):
            raise ValueError("Identifiants de nœuds dupliqués")
        bar_ids = {bar.id for bar in self.bars}
        if len(bar_ids) != len(self.bars):
            raise ValueError("Identifiants de barres dupliqués")
        for bar in self.bars:
            if bar.node1 not in node_ids or bar.node2 not in node_ids:
                raise ValueError(f"Barre {bar.id} : nœud inconnu")
            if bar.node1 == bar.node2:
                raise ValueError(f"Barre {bar.id} : nœuds identiques")
        for support in self.supports:
            if support.node not in node_ids:
                raise ValueError(f"Appui sur nœud inconnu : {support.node}")
        for load in self.loads:
            if load.node is not None and load.node not in node_ids:
                raise ValueError(f"Charge sur nœud inconnu : {load.node}")
            if load.bar is not None and load.bar not in bar_ids:
                raise ValueError(f"Charge sur barre inconnue : {load.bar}")
        return self


def summarize(model: RdmModel) -> dict:
    dof = len(model.nodes) * 3
    return {
        "nodes": len(model.nodes),
        "bars": len(model.bars),
        "supports": len(model.supports),
        "loads": len(model.loads),
        "degrees_of_freedom": dof,
        "units": model.units,
    }


def build_por(model: RdmModel) -> str:
    """Sérialise le modèle au format .POR provisoire (à vérifier avec RDM7)."""
    lines = [
        "# RDM7 - modèle généré par CIVEX",
        "# ATTENTION : format provisoire, à confronter à un .POR de la version installée.",
        f"NOM {model.name}",
        f"UNITES {model.units}",
        "",
        "NOEUDS",
    ]
    for node in model.nodes:
        lines.append(f"N {node.id} {node.x} {node.y}")
    lines.append("")
    lines.append("BARRES")
    for bar in model.bars:
        section = bar.section or "-"
        material = bar.material or "-"
        lines.append(f"B {bar.id} {bar.node1} {bar.node2} {section} {material}")
    lines.append("")
    lines.append("APPUIS")
    for support in model.supports:
        lines.append(f"A {support.node} {support.kind}")
    lines.append("")
    lines.append("CHARGES")
    for load in model.loads:
        target = f"N {load.node}" if load.node else f"B {load.bar}"
        lines.append(f"C {target} {load.fx} {load.fy} {load.mz}")
    lines.append("FIN")
    return "\n".join(lines) + "\n"


def check_availability() -> dict:
    executable = os.getenv("RDM7_EXE", "").strip()
    if not executable:
        return {
            "available": False,
            "reason": "RDM7 non installé : définir RDM7_EXE sur le poste Windows équipé",
            "path": None,
        }
    path = Path(executable)
    if not path.is_file():
        return {
            "available": False,
            "reason": f"Exécutable introuvable : {executable}",
            "path": executable,
        }
    return {"available": True, "reason": "RDM7 détecté", "path": executable}
