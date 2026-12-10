"""Import de tracés : LandXML, DXF, KML/KMZ, GeoJSON, GPX, CSV.

Le système de coordonnées n'est jamais deviné : il vient du fichier (LandXML)
ou est fourni par l'appelant. Sinon, l'import est refusé.
"""
from __future__ import annotations

import io
import json
import math
import zipfile
from dataclasses import dataclass

from defusedxml import ElementTree as DET
from pyproj import Transformer

CRS_ALIASES = {
    "wgs84": "EPSG:4326",
    "epsg:4326": "EPSG:4326",
    "merchich lambert zone 1": "EPSG:26191",
    "merchich lambert zone 2": "EPSG:26192",
    "merchich lambert zone 3": "EPSG:26194",
    "merchich lambert zone 4": "EPSG:26195",
}


class TraceImportError(ValueError):
    """Erreur d'import explicite (format, CRS, géométrie)."""


@dataclass
class ParsedTrace:
    points: list[tuple[float, float, float | None]]
    source_crs: str | None
    fmt: str
    name: str | None = None


def _local(tag: str) -> str:
    return tag.split("}")[-1].lower()


def _dedupe(points: list[tuple[float, float, float | None]]) -> list[tuple[float, float, float | None]]:
    out: list[tuple[float, float, float | None]] = []
    for point in points:
        if not out or point[:2] != out[-1][:2]:
            out.append(point)
    return out


def detect_format(filename: str, data: bytes) -> str:
    lower = (filename or "").lower()
    if lower.endswith(".kmz"):
        return "kmz"
    if lower.endswith(".kml"):
        return "kml"
    if lower.endswith(".dxf"):
        return "dxf"
    if lower.endswith(".geojson") or lower.endswith(".json"):
        return "geojson"
    if lower.endswith(".gpx"):
        return "gpx"
    if lower.endswith(".csv") or lower.endswith(".txt"):
        return "csv"
    if lower.endswith(".landxml"):
        return "landxml"
    if lower.endswith(".xml"):
        head = data[:4000].lower()
        if b"<landxml" in head:
            return "landxml"
        if b"<kml" in head:
            return "kml"
        if b"<gpx" in head:
            return "gpx"
    raise TraceImportError("Format non reconnu")


def normalize_crs(value: str | None) -> str | None:
    if not value:
        return None
    cleaned = value.strip()
    if cleaned.isdigit():
        return f"EPSG:{cleaned}"
    alias = CRS_ALIASES.get(cleaned.lower())
    if alias:
        return alias
    if cleaned.upper().startswith("EPSG:"):
        return cleaned.upper()
    return cleaned


def _parse_kml(data: bytes) -> ParsedTrace:
    root = DET.fromstring(data)
    best: list[tuple[float, float, float | None]] = []
    for element in root.iter():
        if _local(element.tag) == "coordinates" and element.text:
            points = []
            for token in element.text.split():
                parts = token.split(",")
                if len(parts) >= 2:
                    z = float(parts[2]) if len(parts) >= 3 and parts[2].strip() else None
                    points.append((float(parts[0]), float(parts[1]), z))
            if len(points) > len(best):
                best = points
    if not best:
        # gx:Track
        for element in root.iter():
            if _local(element.tag) == "coord" and element.text:
                parts = element.text.split()
                if len(parts) >= 2:
                    best.append((float(parts[0]), float(parts[1]), float(parts[2]) if len(parts) >= 3 else None))
    if len(best) < 2:
        raise TraceImportError("KML sans polyligne exploitable")
    return ParsedTrace(_dedupe(best), "EPSG:4326", "kml")


def _parse_kmz(data: bytes) -> ParsedTrace:
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        kml_name = next((n for n in archive.namelist() if n.lower().endswith(".kml")), None)
        if kml_name is None:
            raise TraceImportError("KMZ sans fichier KML")
        trace = _parse_kml(archive.read(kml_name))
        trace.fmt = "kmz"
        return trace


def _parse_geojson(data: bytes) -> ParsedTrace:
    payload = json.loads(data.decode("utf-8"))

    def walk(node) -> list[tuple[float, float, float | None]] | None:
        if not isinstance(node, dict):
            return None
        kind = node.get("type")
        if kind == "LineString":
            return [
                (float(c[0]), float(c[1]), float(c[2]) if len(c) > 2 else None)
                for c in node.get("coordinates", [])
            ]
        if kind == "Feature":
            return walk(node.get("geometry") or {})
        if kind == "FeatureCollection":
            for feature in node.get("features", []):
                result = walk(feature)
                if result:
                    return result
        return None

    points = walk(payload) or []
    if len(points) < 2:
        raise TraceImportError("GeoJSON sans LineString exploitable")
    return ParsedTrace(_dedupe(points), "EPSG:4326", "geojson")


def _parse_gpx(data: bytes) -> ParsedTrace:
    root = DET.fromstring(data)
    points = []
    for element in root.iter():
        if _local(element.tag) == "trkpt":
            lat = float(element.attrib["lat"])
            lon = float(element.attrib["lon"])
            elevation = None
            for child in element:
                if _local(child.tag) == "ele" and child.text:
                    elevation = float(child.text)
            points.append((lon, lat, elevation))
    if len(points) < 2:
        raise TraceImportError("GPX sans trace exploitable")
    return ParsedTrace(_dedupe(points), "EPSG:4326", "gpx")


def _parse_landxml(data: bytes) -> ParsedTrace:
    root = DET.fromstring(data)
    source_crs = None
    name = None
    for element in root.iter():
        if _local(element.tag) == "coordinatesystem":
            epsg = element.attrib.get("epsgCode") or element.attrib.get("EPSGCode")
            if epsg:
                source_crs = normalize_crs(epsg)
            name = element.attrib.get("name") or name

    points: list[tuple[float, float, float | None]] = []
    # LandXML : les coordonnées sont (northing, easting, elevation) ; pyproj
    # attend (easting, northing). On inverse donc x/y.
    for element in root.iter():
        tag = _local(element.tag)
        if tag in ("start", "end") and element.text:
            values = element.text.split()
            if len(values) >= 2:
                northing, easting = float(values[0]), float(values[1])
                elevation = float(values[2]) if len(values) >= 3 else None
                points.append((easting, northing, elevation))
        elif tag == "pnt" and element.text:
            values = element.text.split()
            if len(values) >= 2:
                northing, easting = float(values[0]), float(values[1])
                elevation = float(values[2]) if len(values) >= 3 else None
                points.append((easting, northing, elevation))

    if len(points) < 2:
        raise TraceImportError("LandXML sans géométrie exploitable")
    return ParsedTrace(_dedupe(points), source_crs, "landxml", name)


def _parse_dxf(data: bytes) -> ParsedTrace:
    import ezdxf

    text = data.decode("utf-8", errors="ignore")
    document = ezdxf.read(io.StringIO(text))
    points: list[tuple[float, float, float | None]] = []
    for entity in document.modelspace():
        kind = entity.dxftype()
        if kind == "LINE":
            points.append((entity.dxf.start.x, entity.dxf.start.y, entity.dxf.start.z))
            points.append((entity.dxf.end.x, entity.dxf.end.y, entity.dxf.end.z))
        elif kind == "LWPOLYLINE":
            for x, y in entity.get_points("xy"):
                points.append((float(x), float(y), None))
        elif kind == "POLYLINE":
            for vertex in entity.vertices:
                loc = vertex.dxf.location
                points.append((loc.x, loc.y, loc.z))
    if len(points) < 2:
        raise TraceImportError("DXF sans polyligne exploitable")
    return ParsedTrace(_dedupe(points), None, "dxf")


def _parse_csv(data: bytes) -> ParsedTrace:
    text = data.decode("utf-8", errors="ignore")
    lines = [line for line in text.splitlines() if line.strip()]
    if not lines:
        raise TraceImportError("Fichier vide")

    delimiter = "," if "," in lines[0] else (";" if ";" in lines[0] else None)
    rows = []
    for line in lines:
        parts = line.replace(";", ",").split(",") if delimiter else line.split()
        rows.append([cell.strip() for cell in parts])

    def is_number(cell: str) -> bool:
        try:
            float(cell)
            return True
        except ValueError:
            return False

    header = None
    if not (len(rows[0]) >= 2 and is_number(rows[0][0]) and is_number(rows[0][1])):
        header = [cell.lower() for cell in rows[0]]
        rows = rows[1:]

    def column(names: list[str]) -> int | None:
        if header is None:
            return None
        for name in names:
            if name in header:
                return header.index(name)
        return None

    ix = column(["x", "easting", "east"])
    iy = column(["y", "northing", "north"])
    iz = column(["z", "elev", "elevation", "alt"])

    points: list[tuple[float, float, float | None]] = []
    for row in rows:
        try:
            if ix is not None and iy is not None:
                x, y = float(row[ix]), float(row[iy])
                z = float(row[iz]) if iz is not None and iz < len(row) and row[iz] else None
            else:
                if len(row) < 2:
                    continue
                x, y = float(row[0]), float(row[1])
                z = float(row[2]) if len(row) > 2 and row[2] else None
        except (ValueError, IndexError):
            continue
        points.append((x, y, z))

    if len(points) < 2:
        raise TraceImportError("CSV sans coordonnées X/Y exploitables")
    return ParsedTrace(_dedupe(points), None, "csv")


_PARSERS = {
    "kml": _parse_kml,
    "kmz": _parse_kmz,
    "geojson": _parse_geojson,
    "gpx": _parse_gpx,
    "landxml": _parse_landxml,
    "dxf": _parse_dxf,
    "csv": _parse_csv,
}


def parse_trace(filename: str, data: bytes) -> ParsedTrace:
    fmt = detect_format(filename, data)
    return _PARSERS[fmt](data)


def to_wgs84(points: list[tuple[float, float, float | None]], source_crs: str | None) -> list[tuple[float, float, float | None]]:
    crs = normalize_crs(source_crs)
    if not crs:
        raise TraceImportError("Système de coordonnées requis (jamais deviné)")
    if crs == "EPSG:4326":
        return list(points)
    try:
        transformer = Transformer.from_crs(crs, "EPSG:4326", always_xy=True)
    except Exception as exc:  # pyproj lève pour un code inconnu
        raise TraceImportError(f"Système de coordonnées invalide : {crs}") from exc
    transformed = []
    for x, y, z in points:
        lon, lat = transformer.transform(x, y)
        transformed.append((float(lon), float(lat), z))
    return transformed


def _haversine(a: tuple[float, float], b: tuple[float, float]) -> float:
    radius = 6371008.8
    lon1, lat1 = math.radians(a[0]), math.radians(a[1])
    lon2, lat2 = math.radians(b[0]), math.radians(b[1])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(h))


def analyze_trace(points: list[tuple[float, float, float | None]]) -> dict:
    if len(points) < 2:
        raise TraceImportError("Au moins deux points sont requis")
    for lon, lat, _ in points:
        if not (-180 <= lon <= 180 and -90 <= lat <= 90):
            raise TraceImportError("Coordonnées hors limites : vérifier le système de référence")

    length = sum(_haversine(points[i - 1][:2], points[i][:2]) for i in range(1, len(points)))
    lons = [p[0] for p in points]
    lats = [p[1] for p in points]
    has_elevation = all(p[2] is not None for p in points)

    coordinates = []
    for lon, lat, z in points:
        coordinates.append([lon, lat] if z is None else [lon, lat, z])

    return {
        "point_count": len(points),
        "length_m": round(length, 2),
        "has_elevation": has_elevation,
        "bbox": {
            "min_lon": min(lons),
            "min_lat": min(lats),
            "max_lon": max(lons),
            "max_lat": max(lats),
        },
        "geojson": {
            "type": "Feature",
            "properties": {"kind": "alignment"},
            "geometry": {"type": "LineString", "coordinates": coordinates},
        },
    }
