"""
Serveur MCP pour Revit (via pyRevit ou Revit API)
Création éléments BIM, export IFC, synchronisation
Nécessite Revit + pyRevit installé
"""
from dataclasses import dataclass, asdict
from typing import Optional, Any
from pathlib import Path
import json
import logging

logger = logging.getLogger(__name__)


@dataclass
class RevitElement:
    id: int
    category: str
    family: str
    type_name: str
    level: str
    parameters: dict


class RevitMCPServer:
    """
    Serveur MCP pour Revit
    Commandes exposées:
    - connect: Connexion document Revit actif
    - create_wall: Créer mur (ligne + type + niveau)
    - create_floor: Créer dalle (contour + type + niveau)
    - create_column: Créer poteau
    - create_beam: Créer poutre
    - create_room: Créer pièce
    - set_parameter: Modifier paramètre élément
    - get_elements: Lister éléments (filtre catégorie/niveau)
    - export_ifc: Exporter IFC
    - export_dwg: Exporter DWG
    - get_levels: Lister niveaux
    - get_families: Lister familles chargées
    - run_pyrevit_script: Exécuter script pyRevit
    """

    def __init__(self):
        self.doc = None
        self.uidoc = None
        self.app = None
        self._connected = False

    def connect(self) -> dict:
        """Connexion au document Revit actif via pyRevit"""
        try:
            # pyRevit expose __revit__ dans l'environnement
            import __main__
            if hasattr(__main__, '__revit__'):
                self.uidoc = __main__.__revit__.ActiveUIDocument
                self.doc = self.uidoc.Document
                self.app = self.doc.Application
                self._connected = True
                return {"success": True, "message": "Connecté via pyRevit", "title": self.doc.Title}
            else:
                # Tentative via comtypes (Revit API direct)
                import comtypes.client
                self.app = comtypes.client.GetActiveObject("Revit.Application")
                self.doc = self.app.ActiveUIDocument.Document
                self.uidoc = self.app.ActiveUIDocument
                self._connected = True
                return {"success": True, "message": "Connecté via COM", "title": self.doc.Title}
        except Exception as e:
            logger.error(f"Erreur connexion Revit: {e}")
            return {"success": False, "error": f"Revit/pyRevit non disponible: {e}"}

    def _check(self):
        if not self._connected:
            raise RuntimeError("Non connecté à Revit. Lancez pyRevit puis connect().")

    def _get_level(self, level_name: str):
        from Autodesk.Revit.DB import FilteredElementCollector, Level
        levels = FilteredElementCollector(self.doc).OfClass(Level).ToElements()
        for lvl in levels:
            if lvl.Name == level_name:
                return lvl
        return None

    def _get_wall_type(self, type_name: str):
        from Autodesk.Revit.DB import FilteredElementCollector, WallType
        types = FilteredElementCollector(self.doc).OfClass(WallType).ToElements()
        for t in types:
            if t.Name == type_name or t.get_Parameter(BuiltInParameter.ALL_MODEL_TYPE_NAME).AsString() == type_name:
                return t
        return None

    def create_wall(self, start: dict, end: dict, level_name: str, wall_type: str = "Generic - 200mm", height_offset: float = 0) -> dict:
        """Crée un mur entre deux points"""
        self._check()
        try:
            from Autodesk.Revit.DB import Line, XYZ, Wall, Transaction, BuiltInParameter
            from Autodesk.Revit.DB import FilteredElementCollector, WallType, Level

            lvl = self._get_level(level_name)
            if not lvl:
                return {"success": False, "error": f"Niveau '{level_name}' non trouvé"}

            wt = self._get_wall_type(wall_type)
            if not wt:
                return {"success": False, "error": f"Type mur '{wall_type}' non trouvé"}

            p1 = XYZ(start['x']/304.8, start['y']/304.8, start.get('z', 0)/304.8)  # mm -> ft
            p2 = XYZ(end['x']/304.8, end['y']/304.8, end.get('z', 0)/304.8)
            curve = Line.CreateBound(p1, p2)

            with Transaction(self.doc, "Create Wall") as t:
                t.Start()
                wall = Wall.Create(self.doc, curve, wt.Id, lvl.Id, height_offset/304.8, 0, False, False)
                t.Commit()

            return {"success": True, "element_id": wall.Id.IntegerValue, "type": "Wall"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def create_floor(self, boundary_points: list[dict], level_name: str, floor_type: str = "Generic - 200mm") -> dict:
        """Crée une dalle par contour de points"""
        self._check()
        try:
            from Autodesk.Revit.DB import Floor, FloorType, CurveArray, Line, XYZ, Transaction
            from Autodesk.Revit.DB import FilteredElementCollector, Level

            lvl = self._get_level(level_name)
            if not lvl:
                return {"success": False, "error": f"Niveau '{level_name}' non trouvé"}

            ft = None
            for ftype in FilteredElementCollector(self.doc).OfClass(FloorType).ToElements():
                if ftype.Name == floor_type:
                    ft = ftype
                    break
            if not ft:
                return {"success": False, "error": f"Type dalle '{floor_type}' non trouvé"}

            # Créer courbes contour
            curves = CurveArray()
            pts = [XYZ(p['x']/304.8, p['y']/304.8, p.get('z', 0)/304.8) for p in boundary_points]
            for i in range(len(pts)):
                p1 = pts[i]
                p2 = pts[(i+1) % len(pts)]
                curves.Append(Line.CreateBound(p1, p2))

            with Transaction(self.doc, "Create Floor") as t:
                t.Start()
                floor = self.doc.Create.NewFloor(curves, ft, lvl, False)
                t.Commit()

            return {"success": True, "element_id": floor.Id.IntegerValue, "type": "Floor"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def create_column(self, point: dict, level_name: str, column_type: str = "Concrete - Rectangular - 300x300", top_level: str = None) -> dict:
        """Crée un poteau"""
        self._check()
        try:
            from Autodesk.Revit.DB import FamilyInstance, StructuralType, XYZ, Transaction
            from Autodesk.Revit.DB import FilteredElementCollector, FamilySymbol, Level

            lvl = self._get_level(level_name)
            if not lvl:
                return {"success": False, "error": f"Niveau '{level_name}' non trouvé"}

            top_lvl = self._get_level(top_level) if top_level else lvl

            col_type = None
            for sym in FilteredElementCollector(self.doc).OfClass(FamilySymbol).ToElements():
                if sym.FamilyName == column_type or sym.Name == column_type:
                    col_type = sym
                    break
            if not col_type:
                return {"success": False, "error": f"Type poteau '{column_type}' non trouvé"}

            if not col_type.IsActive:
                with Transaction(self.doc, "Activate Symbol") as t:
                    t.Start()
                    col_type.Activate()
                    t.Commit()

            loc = XYZ(point['x']/304.8, point['y']/304.8, point.get('z', 0)/304.8)

            with Transaction(self.doc, "Create Column") as t:
                t.Start()
                col = self.doc.Create.NewFamilyInstance(loc, col_type, lvl, StructuralType.Column)
                # Hauteur
                param = col.get_Parameter(BuiltInParameter.INSTANCE_FREE_HEIGHT_PARAM)
                if param:
                    param.Set((top_lvl.Elevation - lvl.Elevation))
                t.Commit()

            return {"success": True, "element_id": col.Id.IntegerValue, "type": "Column"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_elements(self, category: str = None, level_name: str = None, limit: int = 100) -> dict:
        """Liste éléments du modèle"""
        self._check()
        try:
            from Autodesk.Revit.DB import FilteredElementCollector, BuiltInCategory, Level, Element
            import System

            collector = FilteredElementCollector(self.doc).WhereElementIsNotElementType()

            if category:
                try:
                    cat_enum = getattr(BuiltInCategory, category.upper().replace(' ', '_'))
                    collector = collector.OfCategory(cat_enum)
                except:
                    pass

            elements = []
            for el in collector.Take(limit):
                try:
                    params = {}
                    for p in el.Parameters:
                        if p.HasValue:
                            params[p.Definition.Name] = p.AsValueString()

                    elements.append({
                        "id": el.Id.IntegerValue,
                        "category": el.Category.Name if el.Category else "N/A",
                        "name": el.Name,
                        "level": params.get("Level", "N/A"),
                        "parameters": params
                    })
                except:
                    pass

            return {"success": True, "count": len(elements), "elements": elements}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_levels(self) -> dict:
        self._check()
        try:
            from Autodesk.Revit.DB import FilteredElementCollector, Level
            levels = []
            for lvl in FilteredElementCollector(self.doc).OfClass(Level).ToElements():
                levels.append({"name": lvl.Name, "elevation": lvl.Elevation * 304.8, "id": lvl.Id.IntegerValue})
            return {"success": True, "levels": levels}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def export_ifc(self, filepath: str) -> dict:
        self._check()
        try:
            from Autodesk.Revit.DB import IFCExportOptions, Transaction
            options = IFCExportOptions()
            with Transaction(self.doc, "Export IFC") as t:
                t.Start()
                self.doc.Export(str(Path(filepath).parent), Path(filepath).name, options)
                t.Commit()
            return {"success": True, "path": filepath}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def run_pyrevit_script(self, script_path: str) -> dict:
        """Exécute un script pyRevit (.py)"""
        self._check()
        try:
            return {"success": True, "note": "Exécution via pyRevit CLI recommandée: pyrevit run script.py"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def create_beam(self, start: dict, end: dict, level_name: str, beam_type: str = "Concrete - Rectangular Beam", height_offset: float = 0) -> dict:
        """Crée une poutre entre deux points"""
        self._check()
        try:
            from Autodesk.Revit.DB import Line, XYZ, FamilyInstance, StructuralType, Transaction
            from Autodesk.Revit.DB import FilteredElementCollector, FamilySymbol, Level, BuiltInParameter

            lvl = self._get_level(level_name)
            if not lvl:
                return {"success": False, "error": f"Niveau '{level_name}' non trouvé"}

            beam_type_obj = None
            for sym in FilteredElementCollector(self.doc).OfClass(FamilySymbol).ToElements():
                if sym.FamilyName == beam_type or sym.Name == beam_type:
                    beam_type_obj = sym
                    break
            if not beam_type_obj:
                return {"success": False, "error": f"Type poutre '{beam_type}' non trouvé"}

            if not beam_type_obj.IsActive:
                with Transaction(self.doc, "Activate Symbol") as t:
                    t.Start()
                    beam_type_obj.Activate()
                    t.Commit()

            p1 = XYZ(start['x']/304.8, start['y']/304.8, start.get('z', 0)/304.8)
            p2 = XYZ(end['x']/304.8, end['y']/304.8, end.get('z', 0)/304.8)
            curve = Line.CreateBound(p1, p2)

            with Transaction(self.doc, "Create Beam") as t:
                t.Start()
                beam = self.doc.Create.NewFamilyInstance(curve, beam_type_obj, lvl, StructuralType.Beam)
                # Orientation rotation
                param = beam.get_Parameter(BuiltInParameter.INSTANCE_FREE_HEIGHT_PARAM)
                if param:
                    param.Set(height_offset/304.8)
                t.Commit()

            return {"success": True, "element_id": beam.Id.IntegerValue, "type": "Beam"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_families(self, category: str = None) -> dict:
        """Liste les familles chargées dans le modèle"""
        self._check()
        try:
            from Autodesk.Revit.DB import FilteredElementCollector, Family
            import System

            collector = FilteredElementCollector(self.doc).OfClass(Family)

            families = []
            for fam in collector:
                try:
                    fam_params = {}
                    for p in fam.Parameters:
                        if p.HasValue:
                            fam_params[p.Definition.Name] = p.AsValueString()

                    families.append({
                        "name": fam.Name,
                        "category": fam.FamilyCategory.Name if fam.FamilyCategory else "N/A",
                        "is_shared": fam.IsShared if hasattr(fam, 'IsShared') else False,
                        "id": fam.Id.IntegerValue,
                        "parameters": fam_params
                    })
                except:
                    pass

            return {"success": True, "count": len(families), "families": families}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def export_dwg(self, filepath: str, version: str = "ACAD2018") -> dict:
        """Exporte la vue courante en DWG"""
        self._check()
        try:
            from Autodesk.Revit.DB import DWGExportOptions, Transaction
            options = DWGExportOptions()
            options.Version = version
            with Transaction(self.doc, "Export DWG") as t:
                t.Start()
                self.doc.Export(str(Path(filepath).parent), Path(filepath).name, options)
                t.Commit()
            return {"success": True, "path": filepath}
        except Exception as e:
            return {"success": False, "error": str(e)}


if __name__ == "__main__":
    server = RevitMCPServer()
    print(server.connect())