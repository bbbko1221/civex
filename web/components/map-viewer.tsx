"use client";

import {useEffect, useMemo, useRef} from "react";
import {MapContainer, TileLayer, Polyline, CircleMarker, Tooltip, useMap} from "react-leaflet";
import "leaflet/dist/leaflet.css";
import {Canvas, useFrame} from "@react-three/fiber";
import {OrbitControls, Grid, Line} from "@react-three/drei";
import * as THREE from "three";
import dynamic from "next/dynamic";
import {useProjectGeometry, type ProjectGeometry} from "@/lib/use-project-geometry";

const CesiumViewer = dynamic(() => import("@/components/map-viewer-cesium").then((mod) => mod.CesiumViewer), {
  ssr: false,
  loading: () => (
    <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
      Chargement de Cesium...
    </div>
  ),
});

function FitBounds({geometry}: {geometry: ProjectGeometry}) {
  const map = useMap();
  useEffect(() => {
    const coords = [
      ...geometry.points.map((point) => [point.lat, point.lon] as [number, number]),
      ...geometry.routes.flatMap((route) => route.coords),
    ];
    if (!coords.length) return;
    const lats = coords.map((c) => c[0]);
    const lons = coords.map((c) => c[1]);
    map.fitBounds(
      [[Math.min(...lats), Math.min(...lons)], [Math.max(...lats), Math.max(...lons)]],
      {padding: [30, 30], maxZoom: 16},
    );
  }, [geometry, map]);
  return null;
}

function TerrainMesh() {
  const meshRef = useRef<THREE.Mesh>(null);
  const materialRef = useRef<THREE.MeshStandardMaterial>(null);
  const geometry = useMemo(() => {
    const geo = new THREE.PlaneGeometry(18, 18, 120, 120);
    const positions = geo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < positions.count; i++) {
      const x = positions.getX(i);
      const y = positions.getY(i);
      const nx = x / 9;
      const ny = y / 9;
      const z =
        0.45 * Math.exp(-((nx * nx + ny * ny) / 1.4)) * Math.cos(1.3 * nx + 0.8 * ny) +
        0.18 * Math.sin(2.3 * nx + 1.3 * ny) +
        0.12 * Math.cos(3.2 * nx - 2.4 * ny);
      positions.setZ(i, z);
    }
    geo.computeVertexNormals();
    return geo;
  }, []);

  useFrame((state) => {
    if (!materialRef.current) return;
    const t = state.clock.elapsedTime;
    materialRef.current.roughness = THREE.MathUtils.lerp(0.55, 0.85, (Math.sin(t * 0.12) + 1) / 2);
  });

  return (
    <mesh ref={meshRef} geometry={geometry} rotation-x={-Math.PI / 2.2} position={[0, -0.6, 0]} receiveShadow>
      <meshStandardMaterial ref={materialRef} color="#16324A" emissive="#0A1B2A" roughness={0.8} metalness={0.05}/>
    </mesh>
  );
}

function build3D(geometry: ProjectGeometry) {
  const all = [
    ...geometry.points.map((point) => [point.lat, point.lon] as [number, number]),
    ...geometry.routes.flatMap((route) => route.coords),
  ];
  if (!all.length) return {routes: [] as [number, number, number][][], points: [] as [number, number, number][]};

  const avgLat = all.reduce((sum, c) => sum + c[0], 0) / all.length;
  const avgLon = all.reduce((sum, c) => sum + c[1], 0) / all.length;
  const mPerLat = 111320;
  const mPerLon = 111320 * Math.cos((avgLat * Math.PI) / 180);

  let maxAbs = 0;
  const project = (lat: number, lon: number): [number, number] => {
    const x = (lon - avgLon) * mPerLon;
    const z = (lat - avgLat) * mPerLat;
    maxAbs = Math.max(maxAbs, Math.abs(x), Math.abs(z));
    return [x, z];
  };

  const rawRoutes = geometry.routes.map((route) => route.coords.map((c) => project(c[0], c[1])));
  const rawPoints = geometry.points.map((point) => project(point.lat, point.lon));
  const scale = maxAbs > 0 ? 8.5 / maxAbs : 1;

  return {
    routes: rawRoutes.map((route) => route.map(([x, z]) => [x * scale, 2.3, z * scale] as [number, number, number])),
    points: rawPoints.map(([x, z]) => [x * scale, 2.3, z * scale] as [number, number, number]),
  };
}

type MapViewerProps = {
  projectName?: string;
  projectId?: string | number | null;
  apiBaseUrl?: string;
  isDemo?: boolean;
  mode?: "2d" | "3d" | "split" | "cesium";
  onReady?: () => void;
  onError?: (error: string) => void;
};

export function MapViewer({projectName, projectId, apiBaseUrl, isDemo = false, mode = "split", onReady, onError}: MapViewerProps) {
  const isDemoProject = Boolean(isDemo);
  const geometry = useProjectGeometry(projectId, apiBaseUrl);
  const geo3d = useMemo(() => build3D(geometry), [geometry]);
  const hasGeometry = geometry.routes.length > 0 || geometry.points.length > 0;

  const cesiumProps = useMemo(() => ({
    projectId,
    apiBaseUrl,
    isDemo,
    terrainAssetId: 1,
  }), [projectId, apiBaseUrl, isDemo]);

  const EmptyNotice = ({label}: {label: string}) => (
    <div className="pointer-events-none absolute inset-x-2 top-2 z-10 rounded-md border border-border bg-surface/90 px-2 py-1 text-[10px] text-muted-foreground">
      {label}
    </div>
  );

  const render2D = () => (
    <div
      className="relative h-full w-full overflow-hidden"
      data-testid="map-2d"
      data-routes={geometry.routes.length}
      data-points={geometry.points.length}
    >
      <MapContainer center={[29.4, -10.14]} zoom={13} zoomControl={false} attributionControl={false} className="h-full w-full">
        <TileLayer
          url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
          maxZoom={19}
        />
        <FitBounds geometry={geometry}/>
        {geometry.routes.map((route, index) => (
          <Polyline key={`r-${index}`} positions={route.coords} pathOptions={{color: "#35D0E0", weight: 4}}/>
        ))}
        {geometry.points.map((point, index) => (
          <CircleMarker
            key={`p-${index}`}
            center={[point.lat, point.lon]}
            radius={5}
            pathOptions={{color: "#0B1B2B", weight: 2, fillColor: "#60A5FA", fillOpacity: 1}}
          >
            {point.label ? <Tooltip>{point.label}</Tooltip> : null}
          </CircleMarker>
        ))}
      </MapContainer>
      {!hasGeometry && (
        <EmptyNotice label={isDemoProject ? "Démonstration — aucune géométrie projet" : "Aucune donnée cartographique disponible pour ce projet"}/>
      )}
      {hasGeometry && isDemoProject && <EmptyNotice label="Démonstration — données de test du projet 1"/>}
    </div>
  );

  const render3D = () => (
    <div
      className="relative h-full w-full overflow-hidden bg-background"
      data-testid="map-3d"
      data-routes={geo3d.routes.length}
      data-points={geo3d.points.length}
    >
      <Canvas className="h-full w-full" camera={{position: [10, 11, 14], fov: 40}} shadows="soft">
        <color attach="background" args={["#0B1B2B"]}/>
        <fog attach="fog" args={["#0B1B2B", 22, 55]}/>
        <ambientLight intensity={0.6} color="#8BA8C7"/>
        <directionalLight position={[16, 20, 10]} intensity={1.3} color="#FFEDD1"/>
        <pointLight position={[0, 6, 0]} intensity={0.9} color="#60A5FA" distance={18} decay={2}/>
        <TerrainMesh/>
        {geo3d.routes.map((route, index) => (
          <Line key={`line-${index}`} points={route} color="#35D0E0" lineWidth={3}/>
        ))}
        {geo3d.points.map((position, index) => (
          <mesh key={`point-${index}`} position={position}>
            <sphereGeometry args={[0.1, 12, 12]}/>
            <meshStandardMaterial color="#60A5FA" emissive="#1D4ED8" emissiveIntensity={0.5}/>
          </mesh>
        ))}
        <OrbitControls enablePan={true} enableZoom={true} enableRotate={true} minDistance={4} maxDistance={45} target={[0, 1.4, 0]}/>
        <Grid args={[30, 30]} cellSize={0.5} cellColor="#1E3550" sectionSize={2} sectionColor="#2A4A6B" fadeDistance={32}/>
      </Canvas>
      {!hasGeometry && (
        <EmptyNotice label={isDemoProject ? "Démonstration — aucune géométrie projet" : "Aucune donnée cartographique disponible pour ce projet"}/>
      )}
      {hasGeometry && isDemoProject && <EmptyNotice label="Démonstration — données de test du projet 1"/>}
    </div>
  );

  const renderCesium = () => <CesiumViewer {...cesiumProps} onReady={onReady} onError={onError}/>;

  if (mode === "2d") return render2D();
  if (mode === "3d") return render3D();
  if (mode === "cesium") return renderCesium();

  return (
    <div className="grid h-full grid-cols-2">
      {render2D()}
      {render3D()}
    </div>
  );
}
