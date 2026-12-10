"use client";

import {useEffect, useRef, useMemo} from "react";
import {MapContainer, TileLayer, useMap} from "react-leaflet";
import "leaflet/dist/leaflet.css";
import {Canvas, useFrame} from "@react-three/fiber";
import {OrbitControls, Grid} from "@react-three/drei";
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

type MapViewerProps = {
  projectName?: string;
  projectId?: string | number | null;
  apiBaseUrl?: string;
  mode?: "2d" | "3d" | "split" | "cesium";
  onReady?: () => void;
  onError?: (error: string) => void;
};

export function MapViewer({projectName, projectId, apiBaseUrl, mode = "split", onReady, onError}: MapViewerProps) {
  const isDemoProject = projectId === null || projectId === undefined || !/^\d+$/.test(String(projectId));

  // Aucune géométrie projet codée en dur : les vues 2D/3D n'affichent que le
  // fond cartographique / un repère schématique, jamais de faux tracé.
  const cesiumProps = useMemo(() => ({
    projectId,
    apiBaseUrl,
    terrainAssetId: 1,
  }), [projectId, apiBaseUrl]);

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
      </MapContainer>
      {isDemoProject && (
        <div className="pointer-events-none absolute bottom-2 left-2 z-10 rounded-md border border-border bg-surface/90 px-2 py-1 text-[10px] text-warning">
          Données de démonstration — non réelles · aucune géométrie projet
        </div>
      )}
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
        <OrbitControls enablePan={true} enableZoom={true} enableRotate={true} minDistance={3} maxDistance={40} target={[0, 0.7, 4]}/>
        <Grid args={[28, 28]} cellSize={0.5} cellColor="#232D42" sectionSize={2} sectionColor="#2A3650" fadeDistance={28}/>
        <axesHelper args={[0.0001]}/>
      </Canvas>
      {isDemoProject && (
        <div className="pointer-events-none absolute bottom-2 left-2 z-10 rounded-md border border-border bg-surface/90 px-2 py-1 text-[10px] text-warning">
          Visualisation schématique — données de démonstration non réelles
        </div>
      )}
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
