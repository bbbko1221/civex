"use client";

import {useEffect, useState} from "react";

export type GeoPoint = {lat: number; lon: number; label?: string};
export type GeoRoute = {name: string; coords: [number, number][]}; // [lat, lon]
export type ProjectGeometry = {routes: GeoRoute[]; points: GeoPoint[]; loading: boolean};

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000").replace(/\/$/, "");

function parseGeoJson(geojson: unknown, routes: GeoRoute[], points: GeoPoint[]) {
  if (!geojson || typeof geojson !== "object") return;
  const collection = geojson as {type?: string; features?: unknown[]; geometry?: unknown};
  const features =
    collection.type === "FeatureCollection"
      ? collection.features ?? []
      : collection.type === "Feature"
        ? [collection]
        : [];

  for (const raw of features) {
    const feature = raw as {geometry?: {type?: string; coordinates?: unknown}; properties?: Record<string, unknown>};
    const geometry = feature.geometry;
    if (!geometry) continue;

    if (geometry.type === "LineString" && Array.isArray(geometry.coordinates)) {
      const coords = (geometry.coordinates as number[][])
        .filter((c) => Array.isArray(c) && c.length >= 2)
        .map((c) => [Number(c[1]), Number(c[0])] as [number, number]);
      if (coords.length >= 2) {
        routes.push({name: String(feature.properties?.name ?? "Tracé"), coords});
      }
    } else if (geometry.type === "MultiLineString" && Array.isArray(geometry.coordinates)) {
      for (const line of geometry.coordinates as number[][][]) {
        const coords = line
          .filter((c) => Array.isArray(c) && c.length >= 2)
          .map((c) => [Number(c[1]), Number(c[0])] as [number, number]);
        if (coords.length >= 2) routes.push({name: "Tracé", coords});
      }
    } else if (geometry.type === "Point" && Array.isArray(geometry.coordinates)) {
      const c = geometry.coordinates as number[];
      if (c.length >= 2) {
        points.push({
          lon: Number(c[0]),
          lat: Number(c[1]),
          label: String(feature.properties?.label ?? feature.properties?.pk ?? ""),
        });
      }
    }
  }
}

export function useProjectGeometry(
  projectId?: string | number | null,
  apiBaseUrl?: string,
): ProjectGeometry {
  const [geometry, setGeometry] = useState<ProjectGeometry>({routes: [], points: [], loading: false});
  const numericProjectId = projectId === null || projectId === undefined ? "" : String(projectId);
  const hasNumericProjectId = /^\d+$/.test(numericProjectId);

  useEffect(() => {
    if (!hasNumericProjectId) {
      setGeometry({routes: [], points: [], loading: false});
      return;
    }

    let cancelled = false;
    const base = String(apiBaseUrl ?? API_URL).replace(/\/$/, "");
    setGeometry({routes: [], points: [], loading: true});

    (async () => {
      const routes: GeoRoute[] = [];
      const points: GeoPoint[] = [];

      try {
        const response = await fetch(`${base}/api/projects/${numericProjectId}/map-data`);
        if (response.ok) {
          const data = await response.json();
          if (data?.success && data?.geojson) parseGeoJson(data.geojson, routes, points);
        }
      } catch {
        // backend indisponible
      }

      try {
        const response = await fetch(`${base}/api/projects/${numericProjectId}/alignment`, {
          credentials: "include",
        });
        if (response.ok) {
          const data = await response.json();
          if (data?.geojson) parseGeoJson(data.geojson, routes, points);
        }
      } catch {
        // pas de tracé importé
      }

      if (!cancelled) setGeometry({routes, points, loading: false});
    })();

    return () => {
      cancelled = true;
    };
  }, [numericProjectId, hasNumericProjectId, apiBaseUrl]);

  return geometry;
}
