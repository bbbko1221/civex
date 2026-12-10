"""Routes d'import et d'analyse du tracé."""
from __future__ import annotations

import html
import json

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy import func
from sqlalchemy.orm import Session as OrmSession

from .deps import enforce, get_db, require_user
from .geo.importers import (
    TraceImportError,
    analyze_trace,
    normalize_crs,
    parse_trace,
    to_wgs84,
)
from .models import Alignment, User

router = APIRouter(prefix="/api/projects", tags=["geo"])

MAX_UPLOAD_BYTES = 20 * 1024 * 1024
STALE_STEPS = ["cubatures_metres", "estimation_devis"]


def _serialize(alignment: Alignment, include_geometry: bool = True) -> dict:
    payload = {
        "id": alignment.id,
        "version": alignment.version,
        "name": alignment.name,
        "format": alignment.source_format,
        "source_crs": alignment.source_crs,
        "point_count": alignment.point_count,
        "length_m": alignment.length_m,
        "has_elevation": alignment.has_elevation,
        "bbox": json.loads(alignment.bbox),
        "created_at": alignment.created_at.isoformat() if alignment.created_at else None,
    }
    if include_geometry:
        payload["geojson"] = json.loads(alignment.geojson)
    return payload


@router.post("/{project_id}/alignments/import", status_code=201)
async def import_alignment(
    project_id: int,
    file: UploadFile = File(...),
    source_crs: str | None = Form(None),
    name: str | None = Form(None),
    user: User = Depends(require_user),
    db: OrmSession = Depends(get_db),
):
    enforce(db, user, "write", project_id, "trace_en_plan")

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Fichier vide")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="Fichier trop volumineux (max 20 Mo)")

    try:
        trace = parse_trace(file.filename or "", data)
    except TraceImportError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    crs = normalize_crs(source_crs) or trace.source_crs
    if not crs:
        raise HTTPException(
            status_code=400,
            detail="Système de coordonnées requis : il n'est jamais deviné",
        )

    try:
        wgs84_points = to_wgs84(trace.points, crs)
        analysis = analyze_trace(wgs84_points)
    except TraceImportError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    next_version = (
        db.query(func.max(Alignment.version)).filter(Alignment.project_id == project_id).scalar() or 0
    ) + 1

    alignment = Alignment(
        project_id=project_id,
        name=(name or trace.name or file.filename or "Tracé importé")[:255],
        source_format=trace.fmt,
        source_crs=crs,
        version=next_version,
        point_count=analysis["point_count"],
        length_m=analysis["length_m"],
        has_elevation=analysis["has_elevation"],
        geojson=json.dumps(analysis["geojson"]),
        bbox=json.dumps(analysis["bbox"]),
        created_by=user.id,
    )
    db.add(alignment)
    db.commit()
    db.refresh(alignment)

    result = _serialize(alignment)
    result["stale_steps"] = STALE_STEPS
    return result


@router.get("/{project_id}/alignment")
def get_latest_alignment(
    project_id: int, user: User = Depends(require_user), db: OrmSession = Depends(get_db)
):
    enforce(db, user, "read", project_id, "trace_en_plan")
    alignment = (
        db.query(Alignment)
        .filter(Alignment.project_id == project_id)
        .order_by(Alignment.version.desc())
        .first()
    )
    if alignment is None:
        raise HTTPException(status_code=404, detail="Aucun tracé importé")
    return _serialize(alignment)


@router.get("/{project_id}/alignment/export.kml")
def export_latest_alignment_kml(
    project_id: int, user: User = Depends(require_user), db: OrmSession = Depends(get_db)
):
    enforce(db, user, "read", project_id, "trace_en_plan")
    alignment = (
        db.query(Alignment)
        .filter(Alignment.project_id == project_id)
        .order_by(Alignment.version.desc())
        .first()
    )
    if alignment is None:
        raise HTTPException(status_code=404, detail="Aucun tracé importé")

    geometry = json.loads(alignment.geojson)["geometry"]["coordinates"]
    coordinates = " ".join(",".join(str(value) for value in point) for point in geometry)
    name = html.escape(alignment.name or "Tracé importé")
    kml = f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>{name}</name>
<Placemark><name>{name}</name><LineString><coordinates>{coordinates}</coordinates></LineString></Placemark>
</Document></kml>"""
    return Response(content=kml, media_type="application/vnd.google-earth.kml+xml")


@router.get("/{project_id}/alignments")
def list_alignments(
    project_id: int, user: User = Depends(require_user), db: OrmSession = Depends(get_db)
):
    enforce(db, user, "read", project_id, "trace_en_plan")
    rows = (
        db.query(Alignment)
        .filter(Alignment.project_id == project_id)
        .order_by(Alignment.version.desc())
        .all()
    )
    return [_serialize(row, include_geometry=False) for row in rows]
