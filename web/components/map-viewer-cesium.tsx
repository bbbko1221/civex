"use client";

import {useEffect, useRef, useState} from "react";
import {
  Activity,
  MessageSquare,
  Mountain,
  MousePointer2,
  Ruler,
  Square,
  type LucideIcon,
} from "lucide-react";
import {cn} from "@/lib/utils";
import {computePolygonAreaM2} from "@/lib/cesium-geometry";

/**
 * SÉCURITÉ — Jeton Cesium Ion :
 * le jeton précédemment diffusé doit être révoqué par l'utilisateur sur
 * https://ion.cesium.com (page "Access Tokens"). Aucun jeton n'est codé ici :
 * la valeur active est lue uniquement depuis web/.env.local (déjà ignoré par
 * Git) via NEXT_PUBLIC_CESIUM_ION_TOKEN. Le dépôt ne contient aucun secret.
 *
 * Aucun fond de repli OpenStreetMap : sans jeton, on affiche un état explicite
 * "Non disponible — jeton Cesium requis" et aucun viewer n'est instancié.
 */
const CESIUM_BASE_URL = "/cesium/";
const CESIUM_SCRIPT_URL = "/cesium/Cesium.js";
const CESIUM_CSS_URL = "/cesium/Widgets/widgets.css";

let cesiumLoadPromise: Promise<any> | null = null;

/** Charge Cesium une seule fois par page, même avec StrictMode. */
function loadCesium(): Promise<any> {
  if (cesiumLoadPromise) return cesiumLoadPromise;

  cesiumLoadPromise = new Promise<any>((resolve, reject) => {
    if (typeof window === "undefined") {
      reject(new Error("Cesium ne peut être initialisé que dans le navigateur"));
      return;
    }

    // Cesium doit connaître sa base URL AVANT l'ajout du <script>.
    (window as any).CESIUM_BASE_URL = CESIUM_BASE_URL;

    const alreadyLoaded = (window as any).Cesium;
    if (alreadyLoaded) {
      alreadyLoaded.BASE_URL = CESIUM_BASE_URL;
      resolve(alreadyLoaded);
      return;
    }

    if (!document.head.querySelector('link[data-cesium-css="true"]')) {
      const link = document.createElement("link");
      link.rel = "stylesheet";
      link.href = CESIUM_CSS_URL;
      link.dataset.cesiumCss = "true";
      document.head.appendChild(link);
    }

    const onLoad = () => {
      const Cesium = (window as any).Cesium;
      if (!Cesium) {
        reject(new Error("Cesium chargé mais window.Cesium est absent"));
        return;
      }
      Cesium.BASE_URL = CESIUM_BASE_URL;
      resolve(Cesium);
    };
    const onError = () => reject(new Error(`Impossible de charger ${CESIUM_SCRIPT_URL}`));

    let script = document.head.querySelector<HTMLScriptElement>('script[data-cesium-script="true"]');
    if (!script) {
      script = document.createElement("script");
      script.src = CESIUM_SCRIPT_URL;
      script.async = true;
      script.dataset.cesiumScript = "true";
      script.addEventListener("load", onLoad, {once: true});
      script.addEventListener("error", onError, {once: true});
      // Le script et la feuille de style ne sont jamais retirés du DOM.
      document.head.appendChild(script);
    } else {
      script.addEventListener("load", onLoad, {once: true});
      script.addEventListener("error", onError, {once: true});
    }
  });

  return cesiumLoadPromise;
}

function getCesiumIonToken(): string | undefined {
  if (typeof window === "undefined") return undefined;
  try {
    const token = process.env.NEXT_PUBLIC_CESIUM_ION_TOKEN;
    if (token && token.trim().length > 0) return token.trim();
  } catch {
    // variable absente : état "Non disponible"
  }
  return undefined;
}

type ToolId = "navigate" | "measure" | "area" | "annotate" | "profile" | "altitude";

const VISIBLE_TOOLS: Array<{id: ToolId; label: string; icon: LucideIcon}> = [
  {id: "navigate", label: "Navigation", icon: MousePointer2},
  {id: "measure", label: "Mesurer", icon: Ruler},
  {id: "area", label: "Surface", icon: Square},
  {id: "annotate", label: "Annoter", icon: MessageSquare},
  {id: "profile", label: "Profil", icon: Activity},
  {id: "altitude", label: "Coupe alti", icon: Mountain},
];
// leveling, volume et dtm ne sont pas implémentés : ils ne sont pas rendus.

type CesiumViewerProps = {
  projectName?: string;
  projectId?: string | number | null;
  apiBaseUrl?: string;
  isDemo?: boolean;
  ionToken?: string;
  terrainAssetId?: number;
  onReady?: () => void;
  onError?: (error: string) => void;
  onMeasure?: (value: number, unit: string) => void;
  onArea?: (value: number, unit: string) => void;
  onAnnotation?: (text: string) => void;
  onAltitudeCut?: (points: Array<{distance: number; height: number}>) => void;
};

function ProfileSparkline({data, color}: {data: Array<{distance: number; height: number}>; color: string}) {
  if (!data.length) return null;
  const maxH = Math.max(...data.map((p) => p.height));
  const minH = Math.min(...data.map((p) => p.height));
  const range = maxH - minH || 1;
  const points = data
    .map((p, i) => `${data.length === 1 ? 0 : (i / (data.length - 1)) * 200},${80 - ((p.height - minH) / range) * 70}`)
    .join(" ");
  return (
    <>
      <div className="h-24 w-full overflow-hidden rounded border border-border/60 bg-black/40 p-1">
        <svg viewBox="0 0 200 80" className="h-full w-full">
          <polyline points={points} fill="none" stroke={color} strokeWidth="2"/>
        </svg>
      </div>
      <p className="mt-1 text-muted-foreground">{data.length} points</p>
    </>
  );
}

function downloadJson(filename: string, data: any) {
  const blob = new Blob([JSON.stringify(data, null, 2)], {type: "application/json"});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

function downloadCsv(filename: string, rows: Array<Record<string, any>>) {
  if (!rows.length) return;
  const keys = Object.keys(rows[0]);
  const csv = [keys.join(","), ...rows.map((row) => keys.map((k) => JSON.stringify(row[k] ?? "")).join(","))].join("\n");
  const blob = new Blob([csv], {type: "text/csv"});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export function CesiumViewer({
  projectId,
  apiBaseUrl,
  isDemo = false,
  ionToken: ionTokenProp,
  terrainAssetId = 1,
  onReady,
  onError,
  onMeasure,
  onArea,
  onAnnotation,
  onAltitudeCut,
}: CesiumViewerProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const viewerRef = useRef<any>(null);
  const [viewer, setViewer] = useState<any>(null);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [error, setError] = useState<string | null>(null);
  const [activeTool, setActiveTool] = useState<ToolId>("navigate");
  const activeToolRef = useRef<ToolId>("navigate");
  activeToolRef.current = activeTool;
  const [projectDataState, setProjectDataState] = useState<"idle" | "loading" | "loaded" | "empty">("idle");

  // Callbacks stables : les dashboards passent des fonctions inline, qui ne
  // doivent jamais déclencher la recréation du viewer.
  const cb = useRef({onReady, onError, onMeasure, onArea, onAnnotation, onAltitudeCut});
  cb.current = {onReady, onError, onMeasure, onArea, onAnnotation, onAltitudeCut};

  const [measurement, setMeasurement] = useState<string | null>(null);
  const [area, setArea] = useState<string | null>(null);
  const [annotations, setAnnotations] = useState<Array<{id: string; text: string; position: {x: number; y: number}; entityId?: string}>>([]);
  const [profileData, setProfileData] = useState<Array<{distance: number; height: number}> | null>(null);
  const [altitudeCut, setAltitudeCut] = useState<Array<{distance: number; height: number}> | null>(null);
  const [profileUnavailable, setProfileUnavailable] = useState(false);
  const [altitudeUnavailable, setAltitudeUnavailable] = useState(false);
  const [annotationDraft, setAnnotationDraft] = useState<{
    lon: number;
    lat: number;
    height: number;
    text: string;
    editId?: string;
  } | null>(null);

  const measurePointsRef = useRef<any[]>([]);
  const areaPointsRef = useRef<any[]>([]);
  const profilePointsRef = useRef<any[]>([]);
  const altitudePointsRef = useRef<any[]>([]);
  const annotationSeqRef = useRef(0);
  // Entités Cesium par outil : permet de remplacer un dessin au lieu de l'empiler.
  const measureEntitiesRef = useRef<any[]>([]);
  const areaEntitiesRef = useRef<any[]>([]);
  const profileEntitiesRef = useRef<any[]>([]);
  const altitudeEntitiesRef = useRef<any[]>([]);

  const removeEntities = (v: any, entities: any[]) => {
    if (!v || v.isDestroyed?.()) {
      entities.length = 0;
      return;
    }
    for (const entity of entities) {
      try {
        v.entities.remove(entity);
      } catch {
        // entité déjà retirée
      }
    }
    entities.length = 0;
  };

  const clearDrawing = () => {
    const v = viewerRef.current;
    removeEntities(v, measureEntitiesRef.current);
    removeEntities(v, areaEntitiesRef.current);
    removeEntities(v, profileEntitiesRef.current);
    removeEntities(v, altitudeEntitiesRef.current);
    measurePointsRef.current = [];
    areaPointsRef.current = [];
    profilePointsRef.current = [];
    altitudePointsRef.current = [];
    setMeasurement(null);
    setArea(null);
    setProfileData(null);
    setAltitudeCut(null);
    setProfileUnavailable(false);
    setAltitudeUnavailable(false);
  };

  const hasToken = Boolean(ionTokenProp || getCesiumIonToken());
  const numericProjectId = projectId === null || projectId === undefined ? "" : String(projectId);
  const hasNumericProjectId = /^\d+$/.test(numericProjectId);
  // « Démonstration » est un état explicite porté par le projet, jamais déduit
  // d'un identifiant non numérique : un projet créé par l'utilisateur n'est pas une démo.
  const isDemoProject = Boolean(isDemo);

  const addLabel = (Cesium: any, v: any, cartographic: any, text: string, color: string, pixelOffsetY = -16) => {
    if (v.isDestroyed?.()) return null;
    return v.entities.add({
      position: Cesium.Cartesian3.fromDegrees(
        Cesium.Math.toDegrees(cartographic.longitude),
        Cesium.Math.toDegrees(cartographic.latitude),
        cartographic.height + 25,
      ),
      label: {
        text,
        font: "14pt sans-serif",
        style: Cesium.LabelStyle.FILL_AND_OUTLINE,
        outlineWidth: 2,
        verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
        pixelOffset: new Cesium.Cartesian2(0, pixelOffsetY),
        fillColor: Cesium.Color.fromCssColorString(color),
        outlineColor: Cesium.Color.fromCssColorString("#0B0F17"),
      },
    });
  };

  const TERRAIN_SAMPLES_PER_SEGMENT = 32;

  /**
   * Profil le long de TOUS les segments cliqués. Retourne null si le terrain
   * n'est pas disponible : on n'invente jamais une altitude par interpolation.
   */
  const samplePolyline = async (
    Cesium: any,
    v: any,
    points: any[],
  ): Promise<Array<{distance: number; height: number}> | null> => {
    if (points.length < 2) return null;
    if (!v.terrainProvider || typeof Cesium.sampleTerrainMostDetailed !== "function") return null;

    const samples: any[] = [];
    for (let segment = 1; segment < points.length; segment += 1) {
      const startC = Cesium.Cartographic.fromCartesian(points[segment - 1]);
      const endC = Cesium.Cartographic.fromCartesian(points[segment]);
      const firstIndex = segment === 1 ? 0 : 1; // ne pas dupliquer le point de jonction
      for (let i = firstIndex; i <= TERRAIN_SAMPLES_PER_SEGMENT; i += 1) {
        const t = i / TERRAIN_SAMPLES_PER_SEGMENT;
        samples.push(new Cesium.Cartographic(
          startC.longitude + (endC.longitude - startC.longitude) * t,
          startC.latitude + (endC.latitude - startC.latitude) * t,
          0,
        ));
      }
    }

    let resolved: any[];
    try {
      resolved = await Cesium.sampleTerrainMostDetailed(v.terrainProvider, samples);
    } catch {
      return null;
    }
    if (v.isDestroyed?.()) return null;
    if (!Array.isArray(resolved) || resolved.length !== samples.length) return null;
    if (resolved.some((sample) => !Number.isFinite(sample?.height))) return null;

    let distance = 0;
    const result: Array<{distance: number; height: number}> = [];
    for (let i = 0; i < resolved.length; i += 1) {
      if (i > 0) {
        const a = resolved[i - 1];
        const b = resolved[i];
        distance += Cesium.Cartesian3.distance(
          Cesium.Cartesian3.fromRadians(a.longitude, a.latitude, a.height),
          Cesium.Cartesian3.fromRadians(b.longitude, b.latitude, b.height),
        );
      }
      result.push({distance, height: resolved[i].height});
    }
    return result;
  };

  const toolsRef = useRef<Record<ToolId, (v: any, Cesium: any, position: any) => void> | null>(null);
  if (toolsRef.current === null) {
    toolsRef.current = {
      navigate: (v, Cesium) => {
        if (v.isDestroyed?.()) return;
        v.scene.canvas.style.cursor = "grab";
        const c = v.scene.screenSpaceCameraController;
        c.enableRotate = true;
        c.enableTranslate = true;
        c.enableZoom = true;
        c.enableTilt = true;
        c.enableLook = true;
      },

      measure: (v, Cesium, position) => {
        if (v.isDestroyed?.()) return;
        measurePointsRef.current.push(position);
        const points = measurePointsRef.current;
        if (points.length < 2) return;
        const start = points[points.length - 2];
        const end = points[points.length - 1];
        const line = v.entities.add({
          polyline: {
            positions: [start, end],
            width: 4,
            material: new Cesium.PolylineGlowMaterialProperty({
              glowPower: 0.4,
              color: Cesium.Color.fromCssColorString("#EF4444"),
            }),
          },
        });
        measureEntitiesRef.current.push(line);
        const total = points.slice(1).reduce((sum, p, i) => sum + Cesium.Cartesian3.distance(points[i], p), 0);
        const mid = Cesium.Cartesian3.midpoint(start, end, new Cesium.Cartesian3());
        const text = `Distance totale : ${total.toFixed(1)} m`;
        const label = addLabel(Cesium, v, Cesium.Cartographic.fromCartesian(mid), text, "#60A5FA");
        if (label) measureEntitiesRef.current.push(label);
        setMeasurement(text);
        try {
          cb.current.onMeasure?.(total, "m");
        } catch {
          // callback optionnel
        }
      },

      area: (v, Cesium, position) => {
        if (v.isDestroyed?.()) return;
        areaPointsRef.current.push(position);
        const points = areaPointsRef.current;
        if (points.length < 2) return;

        // Remplacer le dessin précédent au lieu d'empiler un polygone par clic.
        removeEntities(v, areaEntitiesRef.current);

        if (points.length === 2) {
          const line = v.entities.add({
            polyline: {
              positions: points,
              width: 3,
              material: new Cesium.PolylineGlowMaterialProperty({
                glowPower: 0.3,
                color: Cesium.Color.fromCssColorString("#10B981"),
              }),
            },
          });
          areaEntitiesRef.current.push(line);
          return;
        }

        const polygon = v.entities.add({
          polygon: {
            hierarchy: points,
            material: Cesium.Color.fromCssColorString("#10B981").withAlpha(0.35),
            outline: false,
          },
        });
        areaEntitiesRef.current.push(polygon);

        const outline = v.entities.add({
          polyline: {
            positions: [...points, points[0]],
            width: 3,
            material: new Cesium.PolylineGlowMaterialProperty({
              glowPower: 0.3,
              color: Cesium.Color.fromCssColorString("#10B981"),
            }),
          },
        });
        areaEntitiesRef.current.push(outline);

        const areaM2 = computePolygonAreaM2(Cesium, points);
        const text = areaM2 > 10000 ? `Surface : ${(areaM2 / 10000).toFixed(2)} ha` : `Surface : ${areaM2.toFixed(1)} m²`;
        const centroid = Cesium.BoundingSphere.fromPoints(points).center;
        const label = addLabel(Cesium, v, Cesium.Cartographic.fromCartesian(centroid), text, "#10B981");
        if (label) areaEntitiesRef.current.push(label);
        setArea(text);
        try {
          cb.current.onArea?.(areaM2, "m2");
        } catch {
          // callback optionnel
        }
      },

      annotate: (v, Cesium, position) => {
        if (v.isDestroyed?.()) return;
        const cartographic = Cesium.Cartographic.fromCartesian(position);
        // Formulaire React dédié : plus de prompt() natif.
        setAnnotationDraft({
          lon: Cesium.Math.toDegrees(cartographic.longitude),
          lat: Cesium.Math.toDegrees(cartographic.latitude),
          height: cartographic.height ?? 0,
          text: "",
        });
      },

      profile: (v, Cesium, position) => {
        if (v.isDestroyed?.()) return;
        profilePointsRef.current.push(position);
        const points = profilePointsRef.current;
        if (points.length < 2) return;

        removeEntities(v, profileEntitiesRef.current);
        const line = v.entities.add({
          polyline: {
            positions: points,
            width: 4,
            material: new Cesium.PolylineGlowMaterialProperty({
              glowPower: 0.3,
              color: Cesium.Color.fromCssColorString("#60A5FA"),
            }),
          },
        });
        profileEntitiesRef.current.push(line);
        const total = points.slice(1).reduce((sum, p, i) => sum + Cesium.Cartesian3.distance(points[i], p), 0);
        const label = addLabel(Cesium, v, Cesium.Cartographic.fromCartesian(position), `Profil : ${total.toFixed(1)} m`, "#60A5FA");
        if (label) profileEntitiesRef.current.push(label);

        void samplePolyline(Cesium, v, points).then((profile) => {
          if (profile && profile.length) {
            setProfileData(profile);
            setProfileUnavailable(false);
          } else {
            // Terrain indisponible : on n'affiche pas de fausse altitude.
            setProfileData(null);
            setProfileUnavailable(true);
          }
        });
      },

      altitude: (v, Cesium, position) => {
        if (v.isDestroyed?.()) return;
        altitudePointsRef.current.push(position);
        const points = altitudePointsRef.current;
        if (points.length < 2) return;

        removeEntities(v, altitudeEntitiesRef.current);
        const line = v.entities.add({
          polyline: {
            positions: points,
            width: 4,
            material: new Cesium.PolylineGlowMaterialProperty({
              glowPower: 0.3,
              color: Cesium.Color.fromCssColorString("#F59E0B"),
            }),
          },
        });
        altitudeEntitiesRef.current.push(line);
        const total = points.slice(1).reduce((sum, p, i) => sum + Cesium.Cartesian3.distance(points[i], p), 0);
        const label = addLabel(Cesium, v, Cesium.Cartographic.fromCartesian(position), `Coupe : ${total.toFixed(1)} m`, "#F59E0B");
        if (label) altitudeEntitiesRef.current.push(label);

        void samplePolyline(Cesium, v, points).then((profile) => {
          if (!profile || !profile.length) {
            setAltitudeCut(null);
            setAltitudeUnavailable(true);
            return;
          }
          setAltitudeCut(profile);
          setAltitudeUnavailable(false);
          try {
            cb.current.onAltitudeCut?.(profile);
          } catch {
            // callback optionnel
          }
        });
      },
    };
  }
  const tools = toolsRef.current;

  // Un seul effet d'initialisation, sans dépendance de callback.
  useEffect(() => {
    const token = ionTokenProp || getCesiumIonToken();
    if (!token) return; // aucun viewer sans jeton Ion

    let dead = false;
    let v: any = null;
    const controller = new AbortController();
    let resizeObserver: ResizeObserver | null = null;

    loadCesium()
      .then((Cesium) => {
        if (dead || !containerRef.current) return;
        try {
          Cesium.Ion.defaultAccessToken = token;
          v = new Cesium.Viewer(containerRef.current, {
            baseLayerPicker: false,
            geocoder: false,
            homeButton: false,
            sceneModePicker: false,
            navigationHelpButton: false,
            animation: false,
            timeline: false,
            fullscreenButton: false,
            vrButton: false,
            infoBox: false,
            selectionIndicator: true,
            requestRenderMode: false,
            scene3DOnly: false,
            shadows: true,
            terrainShadows: Cesium.ShadowMode.ENABLED,
          });
          // StrictMode : le premier effet peut être nettoyé pendant le chargement.
          if (dead) {
            v.destroy();
            v = null;
            return;
          }

          viewerRef.current = v;

          try {
            v.scene.globe.enableLighting = true;
            v.scene.globe.lightColor = new Cesium.Color(1.0, 0.95, 0.8, 1.0);
            v.scene.globe.lightingFadeOutDistance = 80000.0;
            v.scene.backgroundColor = Cesium.Color.fromCssColorString("#0B0F17");
            v.scene.globe.baseColor = Cesium.Color.fromCssColorString("#1a2639");
            v.scene.globe.showGroundAtmosphere = true;
            v.scene.fog.enabled = true;
            v.scene.fog.density = 0.0002;
            v.scene.fog.minimumBrightness = 0.03;
          } catch {
            // réglages esthétiques non critiques
          }

          resizeObserver = new ResizeObserver(() => {
            if (dead || !v || v.isDestroyed?.()) return;
            try {
              v.resize();
            } catch {
              // ignore
            }
          });
          if (containerRef.current) resizeObserver.observe(containerRef.current);

          setViewer(v);
          setStatus("ready");
          try {
            cb.current.onReady?.();
          } catch {
            // callback optionnel
          }

          // MNT réel depuis Ion (aucune géométrie de démonstration ajoutée).
          void (async () => {
            try {
              const provider = await Cesium.CesiumTerrainProvider.fromIonAssetId(terrainAssetId, {
                requestWaterMask: true,
                requestVertexNormals: true,
              });
              if (dead || controller.signal.aborted || !v || v.isDestroyed?.()) return;
              v.terrainProvider = provider;
            } catch {
              // MNT indisponible : la coupe/profile utilisera l'interpolation.
            }
          })();
        } catch (initError: any) {
          if (!dead) {
            const message = initError?.message || "Erreur d'initialisation Cesium";
            setStatus("error");
            setError(message);
            try {
              cb.current.onError?.(message);
            } catch {
              // callback optionnel
            }
          }
        }
      })
      .catch((loadError: any) => {
        if (!dead) {
          const message = loadError?.message || "Impossible de charger Cesium";
          setStatus("error");
          setError(message);
          try {
            cb.current.onError?.(message);
          } catch {
            // callback optionnel
          }
        }
      });

    return () => {
      dead = true;
      controller.abort();
      resizeObserver?.disconnect();
      setViewer(null);
      viewerRef.current = null;
      if (v) {
        try {
          v.destroy();
        } catch {
          // ignore
        }
        v = null;
      }
    };
    // Initialisation unique : le jeton et le terrain sont lus au montage et ne
    // doivent jamais recréer le viewer (voir correctif d'écran noir).
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Données projet : uniquement pour un ID numérique. Aucun mapping implicite
  // "proj_demo_1" -> 1, aucune route codée en dur, aucun flyTo vers une route.
  useEffect(() => {
    const controller = new AbortController();
    if (!hasNumericProjectId) {
      setProjectDataState("empty");
      return;
    }
    if (!viewer || viewer.isDestroyed?.()) return;
    const Cesium = (window as any).Cesium;
    if (!Cesium) {
      setProjectDataState("empty");
      return;
    }

    setProjectDataState("loading");
    const base = String(apiBaseUrl ?? process.env.NEXT_PUBLIC_API_URL ?? "").replace(/\/$/, "");
    const url = `${base}/api/projects/${numericProjectId}/map-data`;

    void (async () => {
      try {
        const response = await fetch(url, {signal: controller.signal});
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data: any = await response.json();
        if (controller.signal.aborted) return;

        const geojson = data?.geojson;
        const features =
          geojson?.type === "FeatureCollection"
            ? geojson.features
            : geojson?.type === "Feature"
              ? [geojson]
              : [];
        if (data?.success !== true || !Array.isArray(features) || features.length === 0) {
          setProjectDataState("empty");
          return;
        }

        const dataSource = await Cesium.GeoJsonDataSource.load(geojson, {clampToGround: true});
        if (controller.signal.aborted || viewer.isDestroyed?.()) return;

        viewer.dataSources.add(dataSource);
        for (const entity of dataSource.entities.values) {
          if (entity.polyline) {
            entity.polyline.width = 8;
            entity.polyline.material = new Cesium.PolylineGlowMaterialProperty({
              glowPower: 0.4,
              color: Cesium.Color.fromCssColorString("#EF4444"),
            });
          }
          if (entity.point && entity.properties && entity.properties.label) {
            const labelText = entity.properties.label.getValue();
            entity.label = {
              text: labelText,
              font: "16pt sans-serif",
              style: Cesium.LabelStyle.FILL_AND_OUTLINE,
              outlineWidth: 3,
              verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
              pixelOffset: new Cesium.Cartesian2(0, -24),
              fillColor: Cesium.Color.fromCssColorString("#60A5FA"),
              outlineColor: Cesium.Color.fromCssColorString("#0B0F17"),
            };
            entity.point.pixelSize = 10;
            entity.point.color = Cesium.Color.fromCssColorString("#3B82F6");
            entity.point.outlineColor = Cesium.Color.fromCssColorString("#0B0F17");
            entity.point.outlineWidth = 3;
          }
        }
        setProjectDataState("loaded");
        try {
          await viewer.flyTo(dataSource);
        } catch {
          // cadrage optionnel
        }
      } catch {
        if (!controller.signal.aborted) setProjectDataState("empty");
      }
    })();

    return () => controller.abort();
  }, [viewer, projectId, apiBaseUrl, hasNumericProjectId, numericProjectId]);

  // Tracé importé (phase 4) : chargé séparément et rafraîchi après un import.
  useEffect(() => {
    if (!viewer || viewer.isDestroyed?.()) return;
    const Cesium = (window as any).Cesium;
    if (!Cesium || !hasNumericProjectId) return;
    const base = String(apiBaseUrl ?? process.env.NEXT_PUBLIC_API_URL ?? "").replace(/\/$/, "");
    if (!base) return;

    let cancelled = false;
    let dataSource: any = null;

    const load = async () => {
      try {
        const response = await fetch(`${base}/api/projects/${numericProjectId}/alignment`, {
          credentials: "include",
        });
        if (!response.ok) return;
        const data = await response.json();
        if (cancelled || !data?.geojson || viewer.isDestroyed?.()) return;
        if (dataSource) {
          try {
            viewer.dataSources.remove(dataSource);
          } catch {
            // déjà retirée
          }
          dataSource = null;
        }
        const ds = await Cesium.GeoJsonDataSource.load(data.geojson, {clampToGround: true});
        if (cancelled || viewer.isDestroyed?.()) return;
        for (const entity of ds.entities.values) {
          if (entity.polyline) {
            entity.polyline.width = 8;
            entity.polyline.material = new Cesium.PolylineGlowMaterialProperty({
              glowPower: 0.5,
              color: Cesium.Color.fromCssColorString("#35D0E0"),
            });
          }
        }
        viewer.dataSources.add(ds);
        dataSource = ds;
        setProjectDataState("loaded");
      } catch {
        // pas de tracé importé ou backend indisponible
      }
    };

    void load();
    const onUpdated = () => void load();
    window.addEventListener("alignment-updated", onUpdated);
    return () => {
      cancelled = true;
      window.removeEventListener("alignment-updated", onUpdated);
      if (dataSource) {
        try {
          viewer.dataSources.remove(dataSource);
        } catch {
          // déjà retirée
        }
      }
    };
  }, [viewer, projectId, apiBaseUrl, hasNumericProjectId, numericProjectId]);

  // Un changement d'outil repart de zéro pour les points en cours de saisie.
  useEffect(() => {
    measurePointsRef.current = [];
    areaPointsRef.current = [];
    profilePointsRef.current = [];
    altitudePointsRef.current = [];
  }, [activeTool]);

  // Événements Cesium (position issue de m.position, pas d'un clic DOM).
  useEffect(() => {
    if (!viewer || viewer.isDestroyed?.()) return;
    const Cesium = (window as any).Cesium;
    if (!Cesium) return;

    const handler = new Cesium.ScreenSpaceEventHandler(viewer.scene.canvas);
    handler.setInputAction(
      (movement: any) => {
        if (viewer.isDestroyed?.()) return;
        let position = viewer.scene.pickPosition(movement.position);
        if (!Cesium.defined(position)) {
          // Repli sur l'ellipsoïde : le clic reste exploitable même sans buffer de profondeur.
          position = viewer.camera.pickEllipsoid(movement.position, viewer.scene.globe.ellipsoid);
        }
        if (!Cesium.defined(position)) return;
        // L'outil courant est lu via une ref : inutile de réattacher le handler
        // (ce qui créait une course lors du changement d'outil).
        tools[activeToolRef.current]?.(viewer, Cesium, position);
      },
      Cesium.ScreenSpaceEventType.LEFT_CLICK,
    );
    return () => handler.destroy();
  }, [viewer, tools]);

  const submitAnnotation = () => {
    if (!annotationDraft) return;
    const text = annotationDraft.text.trim();
    if (!text) return;
    const Cesium = (window as any).Cesium;
    const v = viewerRef.current;

    if (annotationDraft.editId) {
      const existing = annotations.find((item) => item.id === annotationDraft.editId);
      setAnnotations((prev) =>
        prev.map((item) => (item.id === annotationDraft.editId ? {...item, text} : item)),
      );
      const entity = existing?.entityId ? v?.entities.getById(existing.entityId) : null;
      if (entity?.label) entity.label.text = text;
    } else if (Cesium && v && !v.isDestroyed?.()) {
      const entity = v.entities.add({
        position: Cesium.Cartesian3.fromDegrees(annotationDraft.lon, annotationDraft.lat, annotationDraft.height + 30),
        label: {
          text,
          font: "14pt sans-serif",
          style: Cesium.LabelStyle.FILL_AND_OUTLINE,
          outlineWidth: 2,
          verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
          pixelOffset: new Cesium.Cartesian2(0, -16),
          fillColor: Cesium.Color.fromCssColorString("#60A5FA"),
          outlineColor: Cesium.Color.fromCssColorString("#0B0F17"),
        },
        point: {
          pixelSize: 10,
          color: Cesium.Color.fromCssColorString("#3B82F6"),
          outlineColor: Cesium.Color.fromCssColorString("#0B0F17"),
          outlineWidth: 3,
        },
      });
      annotationSeqRef.current += 1;
      const id = `annotation-${annotationSeqRef.current}`;
      setAnnotations((prev) => [
        ...prev,
        {id, text, position: {x: annotationDraft.lon, y: annotationDraft.lat}, entityId: entity.id},
      ]);
      try {
        cb.current.onAnnotation?.(text);
      } catch {
        // callback optionnel
      }
    }
    setAnnotationDraft(null);
  };

  return (
    <div data-testid="cesium-root" data-active-tool={activeTool} className="relative h-full w-full overflow-hidden rounded-xl bg-black">
      {/* Le conteneur est TOUJOURS monté : le chargement est un calque au-dessus. */}
      <div ref={containerRef} data-testid="cesium-container" className="h-full w-full"/>

      {hasToken && status === "loading" && (
        <div data-testid="cesium-loading" className="pointer-events-none absolute inset-0 z-20 flex items-center justify-center bg-black/40 text-sm text-white/80">
          Chargement de Cesium...
        </div>
      )}
      {!hasToken && (
        <div data-testid="cesium-unavailable" className="pointer-events-none absolute inset-0 z-20 flex items-center justify-center bg-[#0B0F17] px-6 text-center text-sm font-medium text-warning">
          Non disponible — jeton Cesium requis
        </div>
      )}
      {status === "error" && (
        <div data-testid="cesium-error" className="absolute inset-0 z-20 flex flex-col items-center justify-center gap-2 bg-[#0B0F17] px-6 text-center">
          <p className="text-sm font-medium text-warning">Cesium n&apos;a pas pu se charger</p>
          <p className="text-xs text-muted-foreground">{error}</p>
        </div>
      )}
      {isDemoProject && (
        <div data-testid="demo-data-notice" className="pointer-events-none absolute left-3 top-3 z-30 rounded-md border border-warning/40 bg-surface/90 px-3 py-1 text-[11px] text-warning backdrop-blur">
          Démonstration — données de test du projet 1
        </div>
      )}
      {projectDataState === "empty" && (
        <div data-testid="no-project-data" className="pointer-events-none absolute bottom-16 left-1/2 z-20 -translate-x-1/2 rounded-md border border-border bg-surface/90 px-3 py-2 text-center text-xs text-muted-foreground backdrop-blur">
          Aucune donnée cartographique disponible pour ce projet
        </div>
      )}

      <div className="absolute bottom-3 left-3 z-30 flex flex-col gap-2">
        <div className="flex items-center gap-1 rounded-lg border border-border bg-surface/90 p-1 backdrop-blur">
          {VISIBLE_TOOLS.map((tool) => (
            <button
              key={tool.id}
              type="button"
              data-testid={`tool-btn-${tool.id}`}
              className={cn(
                "flex h-8 w-8 items-center justify-center rounded-md text-xs transition-colors disabled:cursor-not-allowed disabled:opacity-40",
                activeTool === tool.id ? "bg-border text-foreground" : "text-muted-foreground hover:bg-border/60 hover:text-foreground",
              )}
              disabled={!viewer}
              onClick={() => setActiveTool(tool.id)}
              title={viewer ? tool.label : `${tool.label} — Non disponible`}
            >
              <tool.icon className="h-4 w-4"/>
            </button>
          ))}
          <button
            type="button"
            data-testid="tool-clear"
            className="flex h-8 items-center justify-center rounded-md px-2 text-xs text-muted-foreground transition-colors hover:bg-border/60 hover:text-foreground disabled:cursor-not-allowed disabled:opacity-40"
            disabled={!viewer}
            onClick={clearDrawing}
            title="Effacer les dessins"
          >
            Effacer
          </button>
          <span className="px-2 text-[10px] text-muted-foreground">{viewer ? "Outils" : "Non disponible"}</span>
        </div>
        <div className="flex items-center gap-1 rounded-lg border border-border bg-surface/90 p-1 backdrop-blur">
          <button
            type="button"
            className="flex h-8 items-center justify-center rounded-md px-2 text-xs text-muted-foreground transition-colors hover:bg-border/60 hover:text-foreground"
            onClick={() => downloadJson("btp-cesium-export.json", {measurement, area, annotations, profileData, altitudeCut})}
            title="Export JSON"
          >
            JSON
          </button>
          <button
            type="button"
            className="flex h-8 items-center justify-center rounded-md px-2 text-xs text-muted-foreground transition-colors hover:bg-border/60 hover:text-foreground"
            onClick={() => {
              const rows: Record<string, any>[] = [];
              (profileData || []).forEach((p, i) => rows.push({type: "profile", index: i, distance_m: +p.distance.toFixed(2), height_m: +p.height.toFixed(3)}));
              (altitudeCut || []).forEach((p, i) => rows.push({type: "altitude_cut", index: i, distance_m: +p.distance.toFixed(2), height_m: +p.height.toFixed(3)}));
              annotations.forEach((a, i) => rows.push({type: "annotation", index: i, lon: +a.position.x.toFixed(6), lat: +a.position.y.toFixed(6), text: a.text}));
              downloadCsv("btp-cesium-export.csv", rows);
            }}
            title="Export CSV"
          >
            CSV
          </button>
          <button
            type="button"
            className="flex h-8 items-center justify-center rounded-md px-2 text-xs text-muted-foreground transition-colors hover:bg-border/60 hover:text-foreground disabled:cursor-not-allowed disabled:opacity-40"
            disabled={!viewer}
            onClick={() => {
              if (!viewer || viewer.isDestroyed?.()) return;
              viewer.render();
              const a = document.createElement("a");
              a.href = viewer.canvas.toDataURL("image/png");
              a.download = "btp-cesium-view.png";
              a.click();
            }}
            title="Export image"
          >
            IMG
          </button>
        </div>
      </div>

      {measurement && (
        <div data-testid="cesium-measure-result" className="absolute right-3 top-3 z-30 rounded-lg border border-border bg-surface/90 px-3 py-2 text-xs text-foreground backdrop-blur">
          {measurement}
        </div>
      )}
      {area && (
        <div data-testid="cesium-area-result" className="absolute right-3 top-3 z-30 rounded-lg border border-border bg-surface/90 px-3 py-2 text-xs text-foreground backdrop-blur">
          {area}
        </div>
      )}
      {annotations.length > 0 && (
        <div className="absolute left-3 top-3 z-30 max-w-[220px] space-y-1">
          {annotations.map((item) => (
            <div key={item.id} data-testid="cesium-annotation" className="rounded-md border border-border bg-surface/90 px-3 py-1 text-xs text-foreground backdrop-blur">
              <div className="flex items-center justify-between gap-2">
                <span className="truncate">{item.text}</span>
                <div className="flex items-center gap-1">
                  <button
                    type="button"
                    className="text-muted-foreground hover:text-foreground"
                    onClick={() =>
                      setAnnotationDraft({
                        lon: item.position.x,
                        lat: item.position.y,
                        height: 0,
                        text: item.text,
                        editId: item.id,
                      })
                    }
                    title="Modifier"
                  >
                    ✏️
                  </button>
                  <button
                    type="button"
                    className="text-muted-foreground hover:text-warning"
                    onClick={() => {
                      setAnnotations((prev) => prev.filter((a) => a.id !== item.id));
                      const currentViewer = viewerRef.current;
                      if (currentViewer && item.entityId) currentViewer.entities.removeById(item.entityId);
                    }}
                    title="Supprimer"
                  >
                    🗑️
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
      {profileData && (
        <div data-testid="cesium-profile" className="absolute right-3 top-16 z-30 w-[260px] rounded-lg border border-border bg-surface/90 p-3 text-xs text-foreground backdrop-blur">
          <p className="mb-1 font-semibold">Profil altimétrique</p>
          <ProfileSparkline data={profileData} color="#60A5FA"/>
        </div>
      )}
      {profileUnavailable && !profileData && (
        <div data-testid="cesium-profile-unavailable" className="absolute right-3 top-16 z-30 w-[260px] rounded-lg border border-warning/40 bg-surface/90 p-3 text-xs text-warning backdrop-blur">
          Profil : Non disponible — terrain requis
        </div>
      )}
      {altitudeCut && (
        <div data-testid="cesium-altitude-cut" className="absolute right-3 top-[232px] z-30 w-[260px] rounded-lg border border-border bg-surface/90 p-3 text-xs text-foreground backdrop-blur">
          <p className="mb-1 font-semibold">Coupe altimétrique</p>
          <ProfileSparkline data={altitudeCut} color="#F59E0B"/>
        </div>
      )}
      {altitudeUnavailable && !altitudeCut && (
        <div data-testid="cesium-altitude-unavailable" className="absolute right-3 top-[232px] z-30 w-[260px] rounded-lg border border-warning/40 bg-surface/90 p-3 text-xs text-warning backdrop-blur">
          Coupe : Non disponible — terrain requis
        </div>
      )}

      {annotationDraft && (
        <div className="absolute inset-0 z-40 flex items-center justify-center bg-black/40 p-4" data-testid="annotation-dialog">
          <form
            className="w-80 rounded-lg border border-border bg-surface p-4 shadow-xl"
            onSubmit={(event) => {
              event.preventDefault();
              submitAnnotation();
            }}
          >
            <p className="mb-2 text-sm font-medium">
              {annotationDraft.editId ? "Modifier l'annotation" : "Nouvelle annotation"}
            </p>
            <input
              autoFocus
              value={annotationDraft.text}
              onChange={(event) => setAnnotationDraft({...annotationDraft, text: event.target.value})}
              placeholder="Texte de l'annotation"
              aria-label="Texte de l'annotation"
              className="h-9 w-full rounded-md border border-border bg-background px-3 text-sm text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
            />
            <div className="mt-3 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setAnnotationDraft(null)}
                className="h-8 rounded-md border border-border px-3 text-xs text-muted-foreground hover:text-foreground"
              >
                Annuler
              </button>
              <button
                type="submit"
                disabled={!annotationDraft.text.trim()}
                className="h-8 rounded-md bg-primary px-3 text-xs font-medium text-primary-foreground disabled:opacity-50"
              >
                Valider
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
