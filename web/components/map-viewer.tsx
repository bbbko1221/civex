"use client";

import {useEffect, useRef, useMemo} from "react";
import {MapContainer, TileLayer, Polyline, Marker, Popup, useMap} from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import {Canvas, useFrame} from "@react-three/fiber";
import {OrbitControls, Line, Grid} from "@react-three/drei";
import * as THREE from "three";
import dynamic from "next/dynamic";

const CesiumViewer = dynamic(() => import("@/components/map-viewer-cesium").then((mod) => mod.CesiumViewer), {
  ssr: false,
  loading: () => (
    <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
      Chargement de Cesium...
    </div>
  ),
});

function MapController() {
  const map = useMap();
  useEffect(() => {
    map.setView([29.40, -10.14], 14);
  }, [map]);
  return null;
}

function TerrainMesh() {
  const meshRef = useRef<THREE.Mesh>(null);
  const materialRef = useRef<THREE.MeshStandardMaterial>(null);
  const geometry = useMemo(() => {
    const geo = new THREE.PlaneGeometry(18, 18, 180, 180);
    const positions = geo.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < positions.count; i++) {
      const x = positions.getX(i);
      const y = positions.getY(i);
      const nx = x / 9;
      const ny = y / 9;
      const z =
        0.75 * Math.exp(-((nx * nx + ny * ny) / 1.4)) * Math.cos(1.3 * nx + 0.8 * ny) +
        0.28 * Math.sin(2.3 * nx + 1.3 * ny) +
        0.22 * Math.sin(3.2 * nx - 2.4 * ny) +
        0.12 * Math.cos(5.3 * nx + 4.1 * ny);
      positions.setZ(i, z);
    }
    geo.computeVertexNormals();
    return geo;
  }, []);

  useFrame((state) => {
    if (!materialRef.current) return;
    const t = state.clock.elapsedTime;
    materialRef.current.roughness = THREE.MathUtils.lerp(0.45, 0.8, (Math.sin(t * 0.12) + 1) / 2);
  });

  return (
    <mesh ref={meshRef} geometry={geometry} rotation-x={-Math.PI / 2.2} receiveShadow={true} castShadow={true}>
      <meshStandardMaterial
        ref={materialRef}
        color="#1E6B5A"
        emissive="#0C2B22"
        roughness={0.65}
        metalness={0.12}
      />
    </mesh>
  );
}

function RouteLine() {
  const points = useMemo(() => {
    const pts: THREE.Vector3[] = [];
    for (let i = 0; i <= 120; i++) {
      const t = i / 120;
      const x = -5 + 10 * t;
      const y = 10 * t;
      const z = 0.28 + 0.12 * Math.sin(t * 7) + 0.06 * y + 0.03 * Math.cos(t * 14) + 0.15 * Math.exp(-((x / 5) * (x / 5) + (y / 5) * (y / 5)));
      pts.push(new THREE.Vector3(x, Math.max(z, 0.18), y));
    }
    return pts;
  }, []);

  return <Line points={points} color="#EF4444" lineWidth={5}/>
}

const pkIcon = (label: string) =>
  L.divIcon({
    className: "pk-marker",
    html: `<div style="
      display:inline-flex;align-items:center;gap:4px;
      background:rgba(11,15,23,0.92);color:#60A5FA;
      border:1px solid rgba(59,130,246,0.45);
      padding:2px 8px;border-radius:999px;
      font:600 11px/1.2 ui-monospace,SFMono-Regular,Menlo,monospace;
      box-shadow:0 0 0 1px rgba(15,23,42,0.6), 0 8px 16px rgba(0,0,0,0.35);
      backdrop-filter:blur(6px);
    "><span style="
      width:6px;height:6px;border-radius:999px;
      background:#3B82F6;box-shadow:0 0 0 2px rgba(59,130,246,0.35);
    "/>${label}</div>`,
    iconSize: [60, 24],
    iconAnchor: [30, 12],
  });

export function MapViewer({projectName, mode = "split", onReady, onError, activeTool}: { projectName?: string; mode?: "2d" | "3d" | "split" | "cesium"; onReady?: () => void; onError?: (error: string) => void; activeTool?: "navigate" | "measure" | "area" | "leveling" | "annotate" | "profile" | "volume" | "dtm" | "altitude" }) {
  const route: [number, number][] = useMemo(() => [
    [29.38, -10.16],
    [29.39, -10.15],
    [29.40, -10.14],
    [29.41, -10.13],
    [29.42, -10.12],
  ], []);

  const cesiumProps = useMemo(() => ({
    projectName,
    terrainAssetId: 1,
    bridgeTilesetAssetId: 12345,
    roadGltfUrl: "https://cesium.com/public/Sandcastle/CesiumAir/Cesium_Air.glb",
  }), [projectName]);

  const render2D = () => (
    <div className="h-full w-full overflow-hidden">
      <MapContainer
        center={[29.40, -10.14]}
        zoom={14}
        zoomControl={false}
        attributionControl={false}
        className="h-full w-full"
      >
        <TileLayer
          url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
          maxZoom={19}
        />
        <MapController/>
        <Polyline
          positions={route}
          pathOptions={{color: "#EF4444", weight: 4, opacity: 0.9}}
        />
        {route.map((pos, idx) => (
          <Marker key={pos[0] + "-" + pos[1] + "-" + idx} position={pos as [number, number]} icon={pkIcon(`P${idx + 1}`)}>
            <Popup>{`P${idx + 1}`}</Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );

  const render3D = () => (
    <div className="h-full w-full overflow-hidden bg-background">
      <Canvas className="h-full w-full" camera={{position: [7, 9, 16], fov: 38}} shadows="soft">
        <color attach="background" args={["#0B0F17"]}/>
        <fog attach="fog" args={["#0B0F17", 14, 42]}/>
        <ambientLight intensity={0.5} color="#8BA8C7"/>
        <directionalLight position={[16, 20, 10]} intensity={1.4} color="#FFEDD1" castShadow shadow-mapSize-width={1024} shadow-mapSize-height={1024} shadow-camera-far={60} shadow-camera-left={-18} shadow-camera-right={18} shadow-camera-top={18} shadow-camera-bottom={-18}/>
        <directionalLight position={[-12, 7, -14]} intensity={0.35} color="#7EA8C7"/>
        <pointLight position={[0, 5, 0]} intensity={1.1} color="#60A5FA" distance={14} decay={2}/>
        <TerrainMesh/>
        <RouteLine/>
        <OrbitControls enablePan={true} enableZoom={true} enableRotate={true} minDistance={3} maxDistance={40} target={[0, 0.7, 4]}/>
        <Grid args={[28, 28]} cellSize={0.5} cellColor="#232D42" sectionSize={2} sectionColor="#2A3650" fadeDistance={28}/>
        <axesHelper args={[0.0001]}/>
      </Canvas>
    </div>
  );

  const renderCesium = () => <CesiumViewer {...cesiumProps} onReady={onReady} onError={onError} activeTool={activeTool}/>;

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
