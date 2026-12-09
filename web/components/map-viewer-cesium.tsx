"use client";

import {useEffect, useRef, useState} from "react";
import {cn} from "@/lib/utils";

const CESIUM_PATH = "/cesium/Cesium.js";
const CESIUM_CDN = "https://cesium.com/downloads/cesiumjs/releases/1.144/Build/Cesium/Cesium.js";
const CESIUM_CDN_CSS = "https://cesium.com/downloads/cesiumjs/releases/1.144/Build/Cesium/Widgets/widgets.css";

function getCesiumIonToken() {
  if (typeof window === "undefined") return undefined;
  try {
    const token = process.env.NEXT_PUBLIC_CESIUM_ION_TOKEN;
    if (token && token.trim().length > 0) return token.trim();
  } catch {
    // ignore
  }
  return undefined;
}

type CesiumViewerProps = {
  projectName?: string;
  ionToken?: string;
  terrainAssetId?: number;
  bridgeTilesetAssetId?: number;
  roadGltfUrl?: string;
  onReady?: () => void;
  onError?: (error: string) => void;
  activeTool?: "navigate" | "measure" | "area" | "leveling" | "annotate" | "profile" | "volume" | "dtm" | "altitude";
  onMeasure?: (value: number, unit: string) => void;
  onArea?: (value: number, unit: string) => void;
  onAnnotation?: (text: string) => void;
  onAltitudeCut?: (points: Array<{distance: number; height: number}>) => void;
};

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
  projectName,
  ionToken: ionTokenProp,
  terrainAssetId = 1,
  bridgeTilesetAssetId = 12345,
  roadGltfUrl = "https://cesium.com/public/Sandcastle/CesiumAir/Cesium_Air.glb",
  onReady,
  onError,
  activeTool = "navigate",
  onMeasure,
  onArea,
  onAnnotation,
  onAltitudeCut,
}: CesiumViewerProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const viewerRef = useRef<any>(null);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");
  const [error, setError] = useState<string | null>(null);
  const [timedOut, setTimedOut] = useState(false);
  const statusRef = useRef(status);
  const resizeObserverRef = useRef<ResizeObserver | null>(null);
  const [measurement, setMeasurement] = useState<string | null>(null);
  const [area, setArea] = useState<string | null>(null);
  const [annotations, setAnnotations] = useState<Array<{id: string; text: string; position: {x: number; y: number}; entityId?: string}>>([]);
  const [profileData, setProfileData] = useState<Array<{distance: number; height: number}> | null>(null);
  const [altitudeCut, setAltitudeCut] = useState<Array<{distance: number; height: number}> | null>(null);
  const measurePointsRef = useRef<any[]>([]);
  const measureHandlerRef = useRef<any>(null);
  const annotationModeRef = useRef(false);
  const profileModeRef = useRef(false);
  const areaModeRef = useRef(false);
  const altitudeModeRef = useRef(false);
  const areaPointsRef = useRef<any[]>([]);
  const altitudePointsRef = useRef<any[] | null>(null);
  const cesiumReadyRef = useRef(false);

  useEffect(() => {
    statusRef.current = status;
  }, [status]);

  useEffect(() => {
    if (!containerRef.current || viewerRef.current) return;
    if (!cesiumReadyRef.current) return;

    const clearInteraction = () => {
      if (measureHandlerRef.current && viewerRef.current?.scene?.canvas) {
        try {
          viewerRef.current.scene.canvas.removeEventListener("click", measureHandlerRef.current);
        } catch {
          // ignore cleanup errors
        }
        measureHandlerRef.current = null;
      }
      measurePointsRef.current = [];
      areaPointsRef.current = [];
      altitudePointsRef.current = null;
      setMeasurement(null);
      setArea(null);
      setAltitudeCut(null);
      annotationModeRef.current = false;
      profileModeRef.current = false;
      areaModeRef.current = false;
      altitudeModeRef.current = false;
    };

    const computePolygonAreaM2 = (positions: any[]) => {
      if (positions.length < 3) return 0;
      let area = 0;
      for (let i = 0; i < positions.length; i++) {
        const p1 = Cesium.Cartographic.fromCartesian(positions[i]);
        const p2 = Cesium.Cartographic.fromCartesian(positions[(i + 1) % positions.length]);
        area += Cesium.Math.toDegrees(p2.longitude - p1.longitude) * (Cesium.Math.toDegrees(p1.latitude) + Cesium.Math.toDegrees(p2.latitude));
      }
      return Math.abs(area / 2) * 111320 * 110574;
    };

    const setupMeasureTool = () => {
      clearInteraction();
      measurePointsRef.current = [];
      setMeasurement(null);
      const handler = (e: any) => {
        const cartesian = viewerRef.current.scene.pickPosition(e.position);
        if (!Cesium.defined(cartesian)) return;
        measurePointsRef.current.push(cartesian);
        const count = measurePointsRef.current.length;
        if (count >= 2) {
          const start = measurePointsRef.current[count - 2];
          const end = measurePointsRef.current[count - 1];
          viewerRef.current.entities.add({
            polyline: {
              positions: [start, end],
              width: 4,
              material: new Cesium.PolylineGlowMaterialProperty({
                glowPower: 0.4,
                color: Cesium.Color.fromCssColorString("#EF4444"),
              }),
            },
          });
          const distance = Cesium.Cartesian3.distance(start, end);
          const midCart = Cesium.Cartesian3.midpoint(start, end, new Cesium.Cartesian3());
          const carto = Cesium.Cartographic.fromCartesian(midCart);
          const lon = Cesium.Math.toDegrees(carto.longitude);
          const lat = Cesium.Math.toDegrees(carto.latitude);
          viewerRef.current.entities.add({
            position: Cesium.Cartesian3.fromDegrees(lon, lat, carto.height + 20),
            label: {
              text: `${distance.toFixed(1)} m`,
              font: "14pt sans-serif",
              style: Cesium.LabelStyle.FILL_AND_OUTLINE,
              outlineWidth: 2,
              verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
              pixelOffset: new Cesium.Cartesian2(0, -16),
              fillColor: Cesium.Color.fromCssColorString("#60A5FA"),
              outlineColor: Cesium.Color.fromCssColorString("#0B0F17"),
            },
          });
          const total = measurePointsRef.current.slice(1).reduce((sum, p, i) => {
            const prev = measurePointsRef.current[i];
            return sum + Cesium.Cartesian3.distance(prev, p);
          }, 0);
          setMeasurement(`Distance totale : ${total.toFixed(1)} m`);
          try {
            onMeasure?.(total, "m");
          } catch {
            // ignore callback errors
          }
        }
      };
      viewerRef.current.scene.canvas.addEventListener("click", handler);
      measureHandlerRef.current = handler;
      viewerRef.current.scene.screenSpaceCameraController.enableRotate = true;
      viewerRef.current.scene.screenSpaceCameraController.enableTranslate = true;
      viewerRef.current.scene.screenSpaceCameraController.enableZoom = true;
      viewerRef.current.scene.screenSpaceCameraController.enableTilt = true;
      viewerRef.current.scene.screenSpaceCameraController.enableLook = true;
    };

    const setupAreaTool = () => {
      clearInteraction();
      areaModeRef.current = true;
      areaPointsRef.current = [];
      setArea(null);
      const handler = (e: any) => {
        const cartesian = viewerRef.current.scene.pickPosition(e.position);
        if (!Cesium.defined(cartesian)) return;
        areaPointsRef.current.push(cartesian);
        const count = areaPointsRef.current.length;
        if (count >= 3) {
          viewerRef.current.entities.add({
            polyline: {
              positions: [...areaPointsRef.current, areaPointsRef.current[0]],
              width: 3,
              material: new Cesium.PolylineGlowMaterialProperty({
                glowPower: 0.3,
                color: Cesium.Color.fromCssColorString("#10B981"),
              }),
            },
          });
          const areaM2 = computePolygonAreaM2(areaPointsRef.current);
          const areaText = areaM2 > 10000 ? `Surface : ${(areaM2 / 10000).toFixed(2)} ha` : `Surface : ${areaM2.toFixed(1)} m²`;
          setArea(areaText);
          try {
            onArea?.(areaM2, "m2");
          } catch {
            // ignore callback errors
          }
          const last = areaPointsRef.current[count - 1];
          const carto = Cesium.Cartographic.fromCartesian(last);
          viewerRef.current.entities.add({
            position: Cesium.Cartesian3.fromDegrees(
              Cesium.Math.toDegrees(carto.longitude),
              Cesium.Math.toDegrees(carto.latitude),
              carto.height + 25,
            ),
            label: {
              text: areaText,
              font: "14pt sans-serif",
              style: Cesium.LabelStyle.FILL_AND_OUTLINE,
              outlineWidth: 2,
              verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
              pixelOffset: new Cesium.Cartesian2(0, -16),
              fillColor: Cesium.Color.fromCssColorString("#10B981"),
              outlineColor: Cesium.Color.fromCssColorString("#0B0F17"),
            },
          });
        }
      };
      viewerRef.current.scene.canvas.addEventListener("click", handler);
      measureHandlerRef.current = handler;
      viewerRef.current.scene.screenSpaceCameraController.enableRotate = true;
      viewerRef.current.scene.screenSpaceCameraController.enableTranslate = true;
      viewerRef.current.scene.screenSpaceCameraController.enableZoom = true;
      viewerRef.current.scene.screenSpaceCameraController.enableTilt = true;
      viewerRef.current.scene.screenSpaceCameraController.enableLook = true;
    };

    const setupAnnotationTool = () => {
      clearInteraction();
      annotationModeRef.current = true;
      const handler = (e: any) => {
        const cartesian = viewerRef.current.scene.pickPosition(e.position);
        if (!Cesium.defined(cartesian)) return;
        const carto = Cesium.Cartographic.fromCartesian(cartesian);
        const lon = Cesium.Math.toDegrees(carto.longitude);
        const lat = Cesium.Math.toDegrees(carto.latitude);
        const text = prompt("Annotation :");
        if (!text) return;
        const entity = viewerRef.current.entities.add({
          position: Cesium.Cartesian3.fromDegrees(lon, lat, carto.height + 30),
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
        setAnnotations((prev) => [...prev, {id: `${Date.now()}`, text, position: {x: lon, y: lat}, entityId: entity.id}]);
        try {
          onAnnotation?.(text);
        } catch {
          // ignore callback errors
        }
      };
      viewerRef.current.scene.canvas.addEventListener("click", handler);
      measureHandlerRef.current = handler;
      viewerRef.current.scene.screenSpaceCameraController.enableRotate = true;
      viewerRef.current.scene.screenSpaceCameraController.enableTranslate = true;
      viewerRef.current.scene.screenSpaceCameraController.enableZoom = true;
      viewerRef.current.scene.screenSpaceCameraController.enableTilt = true;
      viewerRef.current.scene.screenSpaceCameraController.enableLook = true;
    };

    const setupProfileTool = () => {
      clearInteraction();
      profileModeRef.current = true;
      measurePointsRef.current = [];
      setProfileData(null);
      const handler = (e: any) => {
        const cartesian = viewerRef.current.scene.pickPosition(e.position);
        if (!Cesium.defined(cartesian)) return;
        measurePointsRef.current.push(cartesian);
        const count = measurePointsRef.current.length;
        if (count >= 2) {
          const start = measurePointsRef.current[0];
          const end = measurePointsRef.current[count - 1];
          viewerRef.current.entities.add({
            polyline: {
              positions: measurePointsRef.current,
              width: 4,
              material: new Cesium.PolylineGlowMaterialProperty({
                glowPower: 0.3,
                color: Cesium.Color.fromCssColorString("#60A5FA"),
              }),
            },
          });
          const totalDistance = Cesium.Cartesian3.distance(start, end);
          const profile: Array<{distance: number; height: number}> = [];
          for (let i = 0; i < measurePointsRef.current.length; i++) {
            const carto = Cesium.Cartographic.fromCartesian(measurePointsRef.current[i]);
            const height = carto.height;
            const ratio = i / (measurePointsRef.current.length - 1);
            const distance = totalDistance * ratio;
            profile.push({distance, height});
          }
          setProfileData(profile);
          const last = measurePointsRef.current[count - 1];
          const carto = Cesium.Cartographic.fromCartesian(last);
          viewerRef.current.entities.add({
            position: Cesium.Cartesian3.fromDegrees(
              Cesium.Math.toDegrees(carto.longitude),
              Cesium.Math.toDegrees(carto.latitude),
              carto.height + 30,
            ),
            label: {
              text: `Profil : ${totalDistance.toFixed(1)} m`,
              font: "14pt sans-serif",
              style: Cesium.LabelStyle.FILL_AND_OUTLINE,
              outlineWidth: 2,
              verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
              pixelOffset: new Cesium.Cartesian2(0, -16),
              fillColor: Cesium.Color.fromCssColorString("#60A5FA"),
              outlineColor: Cesium.Color.fromCssColorString("#0B0F17"),
            },
          });
        }
      };
      viewerRef.current.scene.canvas.addEventListener("click", handler);
      measureHandlerRef.current = handler;
      viewerRef.current.scene.screenSpaceCameraController.enableRotate = true;
      viewerRef.current.scene.screenSpaceCameraController.enableTranslate = true;
      viewerRef.current.scene.screenSpaceCameraController.enableZoom = true;
      viewerRef.current.scene.screenSpaceCameraController.enableTilt = true;
      viewerRef.current.scene.screenSpaceCameraController.enableLook = true;
    };

    const setupAltitudeCutTool = () => {
      clearInteraction();
      altitudeModeRef.current = true;
      altitudePointsRef.current = [];
      setAltitudeCut(null);
      const handler = (e: any) => {
        const cartesian = viewerRef.current.scene.pickPosition(e.position);
        if (!Cesium.defined(cartesian)) return;
        if (!altitudePointsRef.current) altitudePointsRef.current = [];
        altitudePointsRef.current.push(cartesian);
        const count = altitudePointsRef.current.length;
        if (count >= 2) {
          viewerRef.current.entities.add({
            polyline: {
              positions: altitudePointsRef.current,
              width: 4,
              material: new Cesium.PolylineGlowMaterialProperty({
                glowPower: 0.3,
                color: Cesium.Color.fromCssColorString("#F59E0B"),
              }),
            },
          });
          const start = altitudePointsRef.current[0];
          const end = altitudePointsRef.current[count - 1];
          const totalDistance = Cesium.Cartesian3.distance(start, end);
          const profile: Array<{distance: number; height: number}> = [];
          for (let i = 0; i < altitudePointsRef.current.length; i++) {
            const carto = Cesium.Cartographic.fromCartesian(altitudePointsRef.current[i]);
            const height = carto.height;
            const ratio = i / (altitudePointsRef.current.length - 1);
            const distance = totalDistance * ratio;
            profile.push({distance, height});
          }
          setAltitudeCut(profile);
          try {
            onAltitudeCut?.(profile);
          } catch {
            // ignore callback errors
          }
          const last = altitudePointsRef.current[count - 1];
          const carto = Cesium.Cartographic.fromCartesian(last);
          viewerRef.current.entities.add({
            position: Cesium.Cartesian3.fromDegrees(
              Cesium.Math.toDegrees(carto.longitude),
              Cesium.Math.toDegrees(carto.latitude),
              carto.height + 30,
            ),
            label: {
              text: `Coupe : ${totalDistance.toFixed(1)} m`,
              font: "14pt sans-serif",
              style: Cesium.LabelStyle.FILL_AND_OUTLINE,
              outlineWidth: 2,
              verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
              pixelOffset: new Cesium.Cartesian2(0, -16),
              fillColor: Cesium.Color.fromCssColorString("#F59E0B"),
              outlineColor: Cesium.Color.fromCssColorString("#0B0F17"),
            },
          });
        }
      };
      viewerRef.current.scene.canvas.addEventListener("click", handler);
      measureHandlerRef.current = handler;
      viewerRef.current.scene.screenSpaceCameraController.enableRotate = true;
      viewerRef.current.scene.screenSpaceCameraController.enableTranslate = true;
      viewerRef.current.scene.screenSpaceCameraController.enableZoom = true;
      viewerRef.current.scene.screenSpaceCameraController.enableTilt = true;
      viewerRef.current.scene.screenSpaceCameraController.enableLook = true;
    };

    const setupNavigateTool = () => {
      clearInteraction();
      if (viewerRef.current.scene.canvas) {
        viewerRef.current.scene.canvas.style.cursor = "grab";
      }
      viewerRef.current.scene.screenSpaceCameraController.enableRotate = true;
      viewerRef.current.scene.screenSpaceCameraController.enableTranslate = true;
      viewerRef.current.scene.screenSpaceCameraController.enableZoom = true;
      viewerRef.current.scene.screenSpaceCameraController.enableTilt = true;
      viewerRef.current.scene.screenSpaceCameraController.enableLook = true;
    };

    if (activeTool === "measure") setupMeasureTool();
    else if (activeTool === "area") setupAreaTool();
    else if (activeTool === "annotate") setupAnnotationTool();
    else if (activeTool === "profile") setupProfileTool();
    else if (activeTool === "altitude") setupAltitudeCutTool();
    else setupNavigateTool();

    return () => {
      clearInteraction();
    };
  }, [activeTool, onMeasure, onArea, onAnnotation, onAltitudeCut]);

  useEffect(() => {
    const onError = (ev: ErrorEvent) => {
      console.error("[Cesium] window error:", ev.message, ev.error);
    };
    window.addEventListener("error", onError);
    return () => window.removeEventListener("error", onError);
  }, []);

  useEffect(() => {
    if (viewerRef.current) return;

    let cancelled = false;
    let scriptEl: HTMLScriptElement | null = null;
    let linkEl: HTMLLinkElement | null = null;
    let readyTimer: number | undefined;
    let timeoutTimer: number | undefined;

    const ensureContainer = () => containerRef.current;

    const markReady = () => {
      if (!cancelled) {
        setStatus("ready");
        setTimedOut(false);
        cesiumReadyRef.current = true;
        try {
          onReady?.();
        } catch {
          // ignore callback errors
        }
      }
    };

    const resizeViewer = () => {
      if (viewerRef.current && containerRef.current) {
        try {
          viewerRef.current.resize();
        } catch {
          // ignore
        }
      }
    };

    const loadCesiumScript = () => {
      return new Promise((resolve, reject) => {
        if (typeof window !== "undefined" && (window as any).Cesium) {
          (window as any).Cesium.BASE_URL = "/cesium/";
          resolve((window as any).Cesium);
          return;
        }

        const tryLoad = (src: string, cssHref: string) => {
          return new Promise<boolean>((res) => {
            scriptEl = document.createElement("script");
            scriptEl.src = src;
            scriptEl.async = true;
            if (typeof window !== "undefined") {
              (window as any).CESIUM_BASE_URL = "/cesium/";
            }
            scriptEl.onload = () => {
              linkEl = document.createElement("link");
              linkEl.rel = "stylesheet";
              linkEl.href = cssHref;
              document.head.appendChild(linkEl);
              const loaded = typeof (window as any).Cesium !== "undefined";
              if (loaded) {
                (window as any).Cesium.BASE_URL = "/cesium/";
              }
              if (!loaded) {
                console.warn("[Cesium] script loaded but window.Cesium is undefined", {src});
              }
              res(loaded);
            };
            scriptEl.onerror = () => {
              console.warn("[Cesium] script onerror", {src});
              res(false);
            };
            document.head.appendChild(scriptEl);
          });
        };

        tryLoad(CESIUM_PATH, "/cesium/Widgets/widgets.css")
          .then((ok) => {
            if (ok) {
              resolve((window as any).Cesium);
            } else {
              return tryLoad(CESIUM_CDN, CESIUM_CDN_CSS).then((cdnOk) => {
                if (cdnOk) resolve((window as any).Cesium);
                else reject(new Error("Impossible de charger Cesium depuis les assets locaux ou le CDN"));
              });
            }
          });
      });
    };

    const initViewer = (Cesium: any) => {
      const container = ensureContainer();
      if (cancelled || !container) {
        const raf = requestAnimationFrame(() => {
          if (!cancelled && ensureContainer()) {
            initViewer(Cesium);
          } else if (!cancelled) {
            markReady();
          }
        });
        return () => cancelAnimationFrame(raf);
      }

      try {
        const rect = container.getBoundingClientRect();

        if (rect.width === 0 || rect.height === 0) {
          const raf = requestAnimationFrame(() => {
            if (!cancelled && containerRef.current) {
              const r = containerRef.current.getBoundingClientRect();
              if (r.width > 0 && r.height > 0) {
                initViewer(Cesium);
              } else {
                markReady();
              }
            }
          });
          return () => cancelAnimationFrame(raf);
        }

        const resolvedToken = ionTokenProp || getCesiumIonToken();
        if (resolvedToken) {
          try {
            Cesium.Ion.defaultAccessToken = resolvedToken;
          } catch {
            // ignore token errors
          }
        }

        Cesium.BASE_URL = "/cesium/";
        try {
          const originalBuildModuleUrl = Cesium.buildModuleUrl;
          Cesium.buildModuleUrl = function (url: string) {
            const result = originalBuildModuleUrl.call(this, url);
            if (typeof result === "string" && result.indexOf("/undefined/") >= 0) {
              return result.replace("/undefined/", "/cesium/");
            }
            if (typeof result === "string" && result.indexOf("/Build/") === 0) {
              return result.replace("/Build/", "/");
            }
            return result;
          };
        } catch {
          // ignore buildModuleUrl override errors
        }

        const viewer = new Cesium.Viewer(container, {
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

        viewerRef.current = viewer;

        try {
          viewer.scene.globe.enableLighting = true;
          viewer.scene.globe.lightColor = new Cesium.Color(1.0, 0.95, 0.8, 1.0);
          viewer.scene.globe.lightingFadeOutDistance = 80000.0;
          viewer.scene.lightCameraNear = 10.0;
          viewer.scene.lightCameraFar = 500000.0;
          viewer.scene.lightCameraFov = 1.2;
        } catch {
          // ignore lighting config errors
        }

        try {
          viewer.scene.fog.enabled = true;
          viewer.scene.fog.density = 0.0002;
          viewer.scene.fog.minimumBrightness = 0.03;
        } catch {
          // ignore fog config errors
        }

        try {
          viewer.scene.backgroundColor = Cesium.Color.fromCssColorString("#0B0F17");
          viewer.scene.globe.baseColor = Cesium.Color.fromCssColorString("#1a2639");
          viewer.scene.globe.showGroundAtmosphere = true;
        } catch {
          // ignore atmosphere config errors
        }

        const loadTerrain = async () => {
          if (!resolvedToken) {
            console.warn("[Cesium] ion token manquant, MNT ignoré");
            return;
          }

          try {
            const terrainProvider = await Cesium.CesiumTerrainProvider.fromIonAssetId(terrainAssetId, {
              requestWaterMask: true,
              requestVertexNormals: true,
            });
            viewer.terrainProvider = terrainProvider;
          } catch (terrainError) {
            console.warn("[Cesium] MNT non chargé:", terrainError);
          }
        };

        const add3DTilesBridge = async () => {
          if (!resolvedToken) {
            console.warn("[Cesium] ion token manquant, 3D Tiles ignoré");
            return;
          }

          try {
            const tileset = await Cesium.Cesium3DTileset.fromIonAssetId(96188, {
              skipLevelOfDetail: true,
              baseScreenSpaceError: 1024,
              skipScreenSpaceErrorFactor: 16,
              skipLevels: 1,
            });

            viewer.scene.primitives.add(tileset);
            viewer.zoomTo(tileset, new Cesium.HeadingPitchRange(0, Cesium.Math.toRadians(-25), 1200));
          } catch (tilesetError) {
            console.warn("[Cesium] 3D Tiles pont non chargé:", tilesetError);
          }
        };

        const addGlTFRoad = async () => {
          try {
            const route = [
              [-10.16, 29.38, 2],
              [-10.15, 29.39, 2],
              [-10.14, 29.40, 2],
              [-10.13, 29.41, 2],
              [-10.12, 29.42, 2],
            ];

            for (let i = 0; i < route.length - 1; i++) {
              const start = route[i];
              const end = route[i + 1];
              const midLon = (start[0] + end[0]) / 2;
              const midLat = (start[1] + end[1]) / 2;
              const midHeight = (start[2] + end[2]) / 2;

              viewer.entities.add({
                name: "Route segment",
                position: Cesium.Cartesian3.fromDegrees(midLon, midLat, midHeight),
                orientation: Cesium.Transforms.headingPitchRollQuaternion(
                  Cesium.Cartesian3.fromDegrees(midLon, midLat, midHeight),
                  new Cesium.HeadingPitchRoll(
                    Cesium.Math.toRadians(Cesium.Math.toDegrees(Math.atan2(end[1] - start[1], end[0] - start[0]))),
                    0,
                    0
                  )
                ),
                box: {
                  dimensions: new Cesium.Cartesian3(0.02, 0.003, 0.01),
                  material: Cesium.Color.fromCssColorString("#374151").withAlpha(0.9),
                  outline: true,
                  outlineColor: Cesium.Color.fromCssColorString("#111827"),
                  outlineWidth: 1,
                },
              });
            }

            const routePoints = route.map((p) => Cesium.Cartesian3.fromDegrees(p[0], p[1], p[2]));
            viewer.entities.add({
              name: "Route center line",
              polyline: {
                positions: routePoints,
                width: 1,
                material: new Cesium.PolylineGlowMaterialProperty({
                  glowPower: 0.2,
                  color: Cesium.Color.fromCssColorString("#F9FAFB"),
                }),
              },
            });
          } catch (gltfError) {
            console.warn("[Cesium] route procédurale non ajoutée:", gltfError);
          }
        };

        const addProfileLines = () => {
          try {
            const positions = [];
            for (let i = 0; i <= 100; i++) {
              const t = i / 100;
              const lon = -10.16 + 0.04 * t;
              const lat = 29.38 + 0.04 * t;
              const height = 250 + 15 * Math.sin(t * Math.PI * 4) + 8 * t;
              positions.push(Cesium.Cartesian3.fromDegrees(lon, lat, height));
            }

            viewer.entities.add({
              name: "Profil en long",
              polyline: {
                positions: positions,
                width: 4,
                material: new Cesium.PolylineGlowMaterialProperty({
                  glowPower: 0.3,
                  color: Cesium.Color.fromCssColorString("#60A5FA"),
                }),
                clampToGround: false,
              },
            });

            viewer.entities.add({
              name: "Profil en travers",
              position: Cesium.Cartesian3.fromDegrees(-10.14, 29.40, 255),
              cylinder: {
                length: 12,
                topRadius: 3.5,
                bottomRadius: 3.5,
                material: Cesium.Color.fromCssColorString("#EF4444").withAlpha(0.35),
                outline: true,
                outlineColor: Cesium.Color.fromCssColorString("#EF4444"),
                outlineWidth: 2,
              },
            });
          } catch (profileError) {
            console.warn("[Cesium] profils non ajoutés:", profileError);
          }
        };

        try {
          const scene = viewer.scene;
          scene.globe.tileLoadProgressEvent.addEventListener((remaining: number) => {
            if (remaining === 0 && !cancelled) {
              markReady();
            }
          });
          readyTimer = window.setTimeout(markReady, 3000);
        } catch {
          markReady();
        }

        const mapDataUrl = "http://localhost:8000/api/projects/1/map-data";

        if (!mapDataUrl) {
          markReady();
        } else {
          fetch(mapDataUrl, {signal: AbortSignal.timeout?.(8000)} as any)
            .then((response) => {
              if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
              }
              return response.json();
            })
            .then((data: any) => {
              if (!data?.success || !data?.geojson) {
                return;
              }

              try {
                const dataSource = Cesium.GeoJsonDataSource.load(data.geojson, {
                  clampToGround: true,
                });

                dataSource.then((ds: any) => {
                  if (cancelled) return;
                  viewer.dataSources.add(ds);
                  const entities = ds.entities.values;
                  const routePoints: any[] = [];

                  entities.forEach((entity: any) => {
                    if (entity.polyline) {
                      const positions = entity.polyline.positions.getValue(viewer.clock.currentTime);
                      if (positions) {
                        routePoints.push(...positions);
                      }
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
                  });

                  if (routePoints.length > 0) {
                    viewer.camera.flyTo({
                      destination: Cesium.BoundingSphere.fromPoints(routePoints).center,
                      orientation: {
                        heading: Cesium.Math.toRadians(0),
                        pitch: Cesium.Math.toRadians(-35),
                        roll: 0,
                      },
                      offset: new Cesium.HeadingPitchRange(0, Cesium.Math.toRadians(-35), 1200),
                    });
                  } else {
                    viewer.camera.setView({
                      destination: Cesium.Cartesian3.fromDegrees(-10.14, 29.40, 1200),
                      orientation: {
                        heading: Cesium.Math.toRadians(0),
                        pitch: Cesium.Math.toRadians(-35),
                        roll: 0,
                      },
                    });
                  }
                }).catch(() => {});
              } catch {
                // ignore project data errors
              }
            })
            .catch(() => {
              // backend indisponible : on continue sans données projet
            })
            .finally(() => {
              if (!cancelled) {
                markReady();
              }
            });
        }

        loadTerrain();
        add3DTilesBridge();
        addGlTFRoad();
        addProfileLines();
      } catch (initError: any) {
        console.error("[Cesium] init error:", initError);
        if (!cancelled) {
          setStatus("error");
          setError(initError?.message || "Erreur inconnue");
          try {
            onError?.(initError?.message || "Erreur inconnue");
          } catch {
            // ignore callback errors
          }
        }
      }
    };

    loadCesiumScript()
      .then((Cesium: any) => initViewer(Cesium))
      .catch((loadError: any) => {
        console.error("[Cesium] load error:", loadError);
        if (!cancelled) {
          setStatus("error");
          setError(loadError?.message || "Impossible de charger Cesium");
          try {
            onError?.(loadError?.message || "Impossible de charger Cesium");
          } catch {
            // ignore callback errors
          }
        }
      });

    timeoutTimer = window.setTimeout(() => {
      if (!cancelled && statusRef.current === "loading") {
        setTimedOut(true);
        markReady();
      }
    }, 10000);

    resizeObserverRef.current = new ResizeObserver(() => resizeViewer());
    if (containerRef.current) {
      resizeObserverRef.current.observe(containerRef.current);
    }

    return () => {
      cancelled = true;
      cesiumReadyRef.current = false;
      if (viewerRef.current) {
        try {
          viewerRef.current.destroy();
        } finally {
          viewerRef.current = null;
        }
      }
      if (readyTimer) clearTimeout(readyTimer);
      if (timeoutTimer) clearTimeout(timeoutTimer);
      if (resizeObserverRef.current) {
        resizeObserverRef.current.disconnect();
        resizeObserverRef.current = null;
      }
      if (scriptEl && scriptEl.parentNode) {
        scriptEl.parentNode.removeChild(scriptEl);
      }
      if (linkEl && linkEl.parentNode) {
        linkEl.parentNode.removeChild(linkEl);
      }
    };
  }, [ionTokenProp, terrainAssetId, bridgeTilesetAssetId, roadGltfUrl, onReady, onError]);

  const tools = [
    {id: "navigate", label: "Navigation", icon: "🖐️"},
    {id: "measure", label: "Mesurer", icon: "📏"},
    {id: "area", label: "Surface", icon: "📐"},
    {id: "leveling", label: "Nivellement", icon: "📐"},
    {id: "annotate", label: "Annoter", icon: "📝"},
    {id: "profile", label: "Profil", icon: "📊"},
    {id: "volume", label: "Volume", icon: "📦"},
    {id: "dtm", label: "MNT", icon: "⛰️"},
    {id: "altitude", label: "Coupe alti", icon: "📉"},
  ];

  if (status === "loading" && !timedOut) {
    return (
      <div className="flex h-full w-full items-center justify-center text-sm text-muted-foreground">
        Chargement de Cesium...
      </div>
    );
  }

  if (status === "error") {
    return (
      <div className="flex h-full w-full flex-col items-center justify-center gap-3 rounded-xl border border-border bg-surface p-6 text-center">
        <p className="text-sm font-medium text-warning">Cesium n&apos;a pas pu se charger</p>
        <p className="text-xs text-muted-foreground">{error}</p>
        <p className="text-xs text-muted-foreground">Vérifiez que les assets Cesium sont bien servis sous /cesium, puis réessayez.</p>
      </div>
    );
  }

  return (
    <div className="relative h-full w-full overflow-hidden rounded-xl bg-black">
      <div ref={containerRef} className="h-full w-full"/>
      {timedOut && (
        <div className="pointer-events-none absolute inset-0 flex items-start justify-center p-3">
          <span className="rounded-md bg-black/60 px-3 py-1 text-xs text-white/80 backdrop-blur">
            Cesium est en cours d&apos;initialisation, le rendu peut prendre quelques secondes.
          </span>
        </div>
      )}
      <div className="absolute bottom-3 left-3 z-10 flex flex-col gap-2">
        <div className="flex items-center gap-1 rounded-lg border border-border bg-surface/90 p-1 backdrop-blur">
          {tools.map((tool) => (
            <button
              key={tool.id}
              type="button"
              className={cn(
                "flex h-8 w-8 items-center justify-center rounded-md text-xs transition-colors",
                activeTool === tool.id ? "bg-border text-foreground" : "text-muted-foreground hover:bg-border/60 hover:text-foreground",
              )}
              onClick={() => {
                const evt = new CustomEvent(`cesium-tool-change`, {detail: {tool: tool.id}});
                window.dispatchEvent(evt);
              }}
              title={tool.label}
            >
              <span className="text-sm">{tool.icon}</span>
            </button>
          ))}
        </div>
        <div className="flex items-center gap-1 rounded-lg border border-border bg-surface/90 p-1 backdrop-blur">
          <button
            type="button"
            className="flex h-8 items-center justify-center rounded-md px-2 text-xs text-muted-foreground transition-colors hover:bg-border/60 hover:text-foreground"
            onClick={() => {
              const data = {
                measurement,
                area,
                annotations,
                profileData,
                altitudeCut,
              };
              downloadJson("btp-cesium-export.json", data);
            }}
            title="Export JSON"
          >
            JSON
          </button>
          <button
            type="button"
            className="flex h-8 items-center justify-center rounded-md px-2 text-xs text-muted-foreground transition-colors hover:bg-border/60 hover:text-foreground"
            onClick={() => {
              const rows: Record<string, any>[] = [];
              (profileData || []).forEach((p, i) => {
                rows.push({type: "profile", index: i, distance_m: +p.distance.toFixed(2), height_m: +p.height.toFixed(3)});
              });
              (altitudeCut || []).forEach((p, i) => {
                rows.push({type: "altitude_cut", index: i, distance_m: +p.distance.toFixed(2), height_m: +p.height.toFixed(3)});
              });
              (annotations || []).forEach((a, i) => {
                rows.push({type: "annotation", index: i, lon: +a.position.x.toFixed(6), lat: +a.position.y.toFixed(6), text: a.text});
              });
              downloadCsv("btp-cesium-export.csv", rows);
            }}
            title="Export CSV"
          >
            CSV
          </button>
          <button
            type="button"
            className="flex h-8 items-center justify-center rounded-md px-2 text-xs text-muted-foreground transition-colors hover:bg-border/60 hover:text-foreground"
            onClick={() => {
              if (!viewerRef.current) return;
              viewerRef.current.render();
              const canvas = viewerRef.current.canvas;
              const url = canvas.toDataURL("image/png");
              const a = document.createElement("a");
              a.href = url;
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
        <div className="absolute right-3 top-3 z-10 rounded-lg border border-border bg-surface/90 px-3 py-2 text-xs text-foreground backdrop-blur">
          {measurement}
        </div>
      )}
      {area && (
        <div className="absolute right-3 top-3 z-10 rounded-lg border border-border bg-surface/90 px-3 py-2 text-xs text-foreground backdrop-blur">
          {area}
        </div>
      )}
      {annotations.length > 0 && (
        <div className="absolute left-3 top-3 z-10 max-w-[220px] space-y-1">
          {annotations.map((item) => (
            <div key={item.id} className="rounded-md border border-border bg-surface/90 px-3 py-1 text-xs text-foreground backdrop-blur">
              <div className="flex items-center justify-between gap-2">
                <span className="truncate">{item.text}</span>
                <div className="flex items-center gap-1">
                  <button
                    type="button"
                    className="text-muted-foreground hover:text-foreground"
                    onClick={() => {
                      const newText = prompt("Modifier l'annotation :", item.text);
                      if (newText === null) return;
                      if (!newText.trim()) return;
                      setAnnotations((prev) => prev.map((a) => (a.id === item.id ? {...a, text: newText.trim()} : a)));
                      if (viewerRef.current && item.entityId) {
                        const entity = viewerRef.current.entities.getById(item.entityId);
                        if (entity && entity.label) {
                          entity.label.text = newText.trim();
                        }
                      }
                    }}
                    title="Modifier"
                  >
                    ✏️
                  </button>
                  <button
                    type="button"
                    className="text-muted-foreground hover:text-warning"
                    onClick={() => {
                      setAnnotations((prev) => prev.filter((a) => a.id !== item.id));
                      if (viewerRef.current && item.entityId) {
                        viewerRef.current.entities.removeById(item.entityId);
                      }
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
      {(profileData || altitudeCut) && (
        <div className="absolute right-3 top-3 z-10 max-w-[260px] rounded-lg border border-border bg-surface/90 p-3 text-xs text-foreground backdrop-blur">
          <p className="mb-1 font-semibold">Profil / coupe altimétrique</p>
          <div className="h-24 w-full overflow-hidden rounded border border-border/60 bg-black/40 p-1">
            <svg viewBox="0 0 200 80" className="h-full w-full">
              {(() => {
                const data = profileData || altitudeCut;
                if (!data || data.length === 0) return null;
                const maxH = Math.max(...data.map((p) => p.height));
                const minH = Math.min(...data.map((p) => p.height));
                const range = maxH - minH || 1;
                const points = data
                  .map((p, i) => {
                    const x = (i / (data.length - 1)) * 200;
                    const y = 80 - ((p.height - minH) / range) * 70;
                    return `${x},${y}`;
                  })
                  .join(" ");
                return <polyline points={points} fill="none" stroke={profileData ? "#60A5FA" : "#F59E0B"} strokeWidth="2"/>;
              })()}
            </svg>
          </div>
          <p className="mt-1 text-muted-foreground">{(profileData || altitudeCut)!.length} points</p>
        </div>
      )}
    </div>
  );
}
