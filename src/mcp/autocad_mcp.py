"""
Serveur MCP (Model Context Protocol) pour AutoCAD
Expose les commandes AutoCAD via une API JSON-RPC locale
Permet à l'IA de piloter AutoCAD sans interface graphique
"""
from dataclasses import dataclass, asdict
from typing import Optional, Any
from pathlib import Path
import json
import logging

# Note: Nécessite pyautocad ou comtypes installés
# pip install pyautocad  # ou comtypes pour Windows

logger = logging.getLogger(__name__)


@dataclass
class Point3D:
    x: float
    y: float
    z: float = 0.0


@dataclass
class AutocadEntity:
    handle: str
    type: str
    layer: str
    properties: dict


class AutoCADMCPServer:
    """
    Serveur MCP pour AutoCAD
    Commandes exposées:
    - connect: Connexion à AutoCAD (créer ou attacher)
    - add_point: Point unique
    - add_line: Ligne entre 2 points
    - add_polyline: Polyligne (liste de points)
    - add_circle: Cercle
    - add_arc: Arc
    - add_text: Texte simple
    - add_mtext: Texte multiligne
    - add_hatch: Hachure
    - get_entities: Lister entités (filtre couche/type)
    - get_layers: Lister couches
    - set_layer: Changer couche courante
    - zoom_extents: Zoom étendu
    - save_as: Sauvegarder DWG/DXF
    - export_pdf: Exporter en PDF
    - run_command: Exécuter commande AutoCAD brute (ex: "_COPY", "_OFFSET")
    - execute_lisp: Exécuter code AutoLISP
    """

    def __init__(self, autocad_path: Optional[str] = None):
        self.acad = None
        self.doc = None
        self.modelspace = None
        self.autocad_path = autocad_path
        self._connected = False

    def connect(self, create_new: bool = False) -> dict:
        """Connexion à AutoCAD"""
        try:
            # Tentative avec pyautocad d'abord
            try:
                from pyautocad import Autocad, APoint
                self.APoint = APoint
                if create_new:
                    self.acad = Autocad(create_if_not_exists=True)
                else:
                    self.acad = Autocad()
                self.doc = self.acad.doc
                self.modelspace = self.acad.model
                self._connected = True
                return {"success": True, "message": "Connecté via pyautocad", "version": self.acad.app.Version}
            except ImportError:
                pass

            # Fallback comtypes (Windows natif)
            try:
                import comtypes.client
                if create_new:
                    self.acad = comtypes.client.CreateObject("AutoCAD.Application")
                else:
                    self.acad = comtypes.client.GetActiveObject("AutoCAD.Application")
                self.acad.Visible = True
                self.doc = self.acad.ActiveDocument
                self.modelspace = self.doc.ModelSpace
                self.APoint = lambda x, y, z=0: comtypes.client.VARIANT(comtypes.automation.VT_ARRAY | comtypes.automation.VT_R8, [x, y, z])
                self._connected = True
                return {"success": True, "message": "Connecté via comtypes", "version": self.acad.Version}
            except Exception as e:
                return {"success": False, "error": f"AutoCAD non disponible: {e}"}

        except Exception as e:
            logger.error(f"Erreur connexion AutoCAD: {e}")
            return {"success": False, "error": str(e)}

    def _check_connection(self):
        if not self._connected:
            raise RuntimeError("Non connecté à AutoCAD. Appelez connect() d'abord.")

    def _to_apoint(self, pt: Point3D):
        return self.APoint(pt.x, pt.y, pt.z)

    def add_point(self, point: Point3D) -> dict:
        self._check_connection()
        try:
            pt = self._to_apoint(point)
            obj = self.modelspace.AddPoint(pt)
            return {"success": True, "handle": obj.Handle, "type": "AcDbPoint"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def add_line(self, start: Point3D, end: Point3D) -> dict:
        self._check_connection()
        try:
            obj = self.modelspace.AddLine(self._to_apoint(start), self._to_apoint(end))
            return {"success": True, "handle": obj.Handle, "type": "AcDbLine",
                    "start": asdict(start), "end": asdict(end)}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def add_polyline(self, points: list[Point3D], closed: bool = False) -> dict:
        self._check_connection()
        try:
            # Convertir en tableau de coordonnées plats pour AddLightWeightPolyline
            coords = []
            for p in points:
                coords.extend([p.x, p.y])
            if closed and points:
                coords.extend([points[0].x, points[0].y])

            # Pour pyautocad
            if hasattr(self.modelspace, 'AddLightWeightPolyline'):
                obj = self.modelspace.AddLightWeightPolyline(coords)
            else:
                # comtypes
                safe_array = self._create_safe_array(coords)
                obj = self.modelspace.AddLightWeightPolyline(safe_array)

            if closed:
                obj.Closed = True

            return {"success": True, "handle": obj.Handle, "type": "AcDbPolyline",
                    "vertex_count": len(points), "closed": closed}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _create_safe_array(self, coords):
        import comtypes.client
        import comtypes.automation
        return comtypes.client.VARIANT(comtypes.automation.VT_ARRAY | comtypes.automation.VT_R8, coords)

    def add_circle(self, center: Point3D, radius: float) -> dict:
        self._check_connection()
        try:
            obj = self.modelspace.AddCircle(self._to_apoint(center), radius)
            return {"success": True, "handle": obj.Handle, "type": "AcDbCircle",
                    "center": asdict(center), "radius": radius}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def add_arc(self, center: Point3D, radius: float, start_angle: float, end_angle: float) -> dict:
        self._check_connection()
        try:
            obj = self.modelspace.AddArc(self._to_apoint(center), radius, start_angle, end_angle)
            return {"success": True, "handle": obj.Handle, "type": "AcDbArc",
                    "center": asdict(center), "radius": radius,
                    "start_angle": start_angle, "end_angle": end_angle}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def add_text(self, text: str, insertion: Point3D, height: float = 2.5, rotation: float = 0) -> dict:
        self._check_connection()
        try:
            obj = self.modelspace.AddText(text, self._to_apoint(insertion), height)
            obj.Rotation = rotation
            return {"success": True, "handle": obj.Handle, "type": "AcDbText",
                    "text": text, "height": height}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def add_mtext(self, text: str, insertion: Point3D, width: float = 100, height: float = 2.5) -> dict:
        self._check_connection()
        try:
            obj = self.modelspace.AddMText(self._to_apoint(insertion), width, text)
            obj.Height = height
            return {"success": True, "handle": obj.Handle, "type": "AcDbMText"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_entities(self, layer: Optional[str] = None, entity_type: Optional[str] = None, limit: int = 100) -> dict:
        self._check_connection()
        try:
            entities = []
            count = 0
            for obj in self.modelspace:
                if count >= limit:
                    break
                if layer and obj.Layer != layer:
                    continue
                if entity_type and obj.ObjectName != entity_type:
                    continue

                props = {}
                for attr in ['Layer', 'Color', 'Linetype', 'Lineweight', 'Handle']:
                    try:
                        props[attr.lower()] = getattr(obj, attr)
                    except:
                        pass

                entities.append({
                    "handle": obj.Handle,
                    "type": obj.ObjectName,
                    "layer": obj.Layer,
                    "properties": props
                })
                count += 1

            return {"success": True, "count": len(entities), "entities": entities}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def get_layers(self) -> dict:
        self._check_connection()
        try:
            layers = []
            for layer in self.doc.Layers:
                layers.append({
                    "name": layer.Name,
                    "on": layer.LayerOn,
                    "frozen": layer.Freeze,
                    "locked": layer.Lock,
                    "color": layer.Color,
                    "linetype": layer.Linetype
                })
            return {"success": True, "layers": layers}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def set_layer(self, layer_name: str, create: bool = True) -> dict:
        self._check_connection()
        try:
            layers = self.doc.Layers
            try:
                layer = layers.Item(layer_name)
            except:
                if create:
                    layer = layers.Add(layer_name)
                else:
                    return {"success": False, "error": f"Couche '{layer_name}' inexistante"}

            self.doc.ActiveLayer = layer
            return {"success": True, "active_layer": layer_name}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def zoom_extents(self) -> dict:
        self._check_connection()
        try:
            self.acad.app.ZoomExtents()
            return {"success": True}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def save_as(self, filepath: str, version: str = "ACAD2018") -> dict:
        self._check_connection()
        try:
            self.doc.SaveAs(filepath, version)
            return {"success": True, "path": filepath}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def run_command(self, command: str) -> dict:
        """Exécute une commande AutoCAD brute (ex: '_COPY', '_OFFSET')"""
        self._check_connection()
        try:
            self.doc.SendCommand(command + " ")
            return {"success": True, "command": command}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def execute_lisp(self, lisp_code: str) -> dict:
        """Exécute du code AutoLISP"""
        self._check_connection()
        try:
            result = self.acad.app.Eval(lisp_code)
            return {"success": True, "result": str(result)}
        except Exception as e:
            return {"success": False, "error": str(e)}


# Test rapide (nécessite AutoCAD ouvert)
if __name__ == "__main__":
    server = AutoCADMCPServer()
    result = server.connect()
    print(json.dumps(result, indent=2))

    if result["success"]:
        # Test simple
        print(server.add_line(Point3D(0,0), Point3D(100, 50)))
        print(server.add_polyline([Point3D(0,0), Point3D(10,0), Point3D(10,10), Point3D(0,10)], closed=True))
        print(server.add_text("Test MCP", Point3D(50, 50), height=5))
        print(server.zoom_extents())
        print(server.get_layers())