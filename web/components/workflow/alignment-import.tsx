"use client";

import {useRef, useState} from "react";
import {Upload, Download, Loader2, CheckCircle2, AlertTriangle} from "lucide-react";
import {useProject} from "@/components/providers/project-provider";

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

const CRS_OPTIONS = [
  {value: "", label: "CRS déclaré dans le fichier (sinon requis)"},
  {value: "EPSG:26191", label: "Merchich Lambert zone 1 (26191)"},
  {value: "EPSG:26192", label: "Merchich Lambert zone 2 (26192)"},
  {value: "EPSG:26194", label: "Merchich Lambert zone 3 (26194)"},
  {value: "EPSG:26195", label: "Merchich Lambert zone 4 (26195)"},
  {value: "EPSG:4326", label: "WGS84 (4326)"},
];

type ImportResult = {
  format: string;
  point_count: number;
  length_m: number;
  version: number;
  source_crs: string;
};

export function AlignmentImport() {
  const {currentProject} = useProject();
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [crs, setCrs] = useState("");
  const [busy, setBusy] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ImportResult | null>(null);

  const projectKey = currentProject?.metadata.sourceProjectId ?? currentProject?.metadata.id ?? "";
  const numericProject = /^\d+$/.test(String(projectKey));

  const upload = async () => {
    if (!file || !numericProject) return;
    setBusy(true);
    setError(null);
    setResult(null);

    const form = new FormData();
    form.append("file", file);
    if (crs) form.append("source_crs", crs);

    try {
      const response = await fetch(`${API_URL}/api/projects/${projectKey}/alignments/import`, {
        method: "POST",
        credentials: "include",
        body: form,
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(data.detail || "Import impossible");
      }
      setResult(data as ImportResult);
      window.dispatchEvent(new CustomEvent("alignment-updated"));
      setFile(null);
      if (inputRef.current) inputRef.current.value = "";
    } catch (err) {
      setError(err instanceof Error ? err.message : "Import impossible");
    } finally {
      setBusy(false);
    }
  };

  const exportKml = async () => {
    if (!numericProject) return;
    setError(null);
    setExporting(true);
    try {
      const response = await fetch(`${API_URL}/api/projects/${projectKey}/alignment/export.kml`, {
        credentials: "include",
      });
      if (!response.ok) throw new Error("Aucun tracé à exporter pour ce projet");
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = `trace-${projectKey}.kml`;
      anchor.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Export impossible");
    } finally {
      setExporting(false);
    }
  };

  return (
    <div className="rounded-lg border border-border bg-surface p-4">
      <div className="mb-3 flex items-center gap-2">
        <Upload className="h-4 w-4 text-primary"/>
        <h3 className="text-sm font-semibold">Importer le tracé</h3>
      </div>

      <p className="mb-3 text-xs text-muted-foreground">
        Formats acceptés : LandXML, DXF, KML/KMZ, GeoJSON, GPX, CSV/TXT. Le système
        de coordonnées n&apos;est jamais deviné.
      </p>

      {!numericProject ? (
        <p className="rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-xs text-warning">
          Sélectionnez un projet relié à la base (par exemple le projet de démonstration)
          pour importer un tracé.
        </p>
      ) : (
        <div className="space-y-3">
          <div
            onClick={() => inputRef.current?.click()}
            onDragOver={(event) => event.preventDefault()}
            onDrop={(event) => {
              event.preventDefault();
              const dropped = event.dataTransfer.files?.[0] ?? null;
              if (dropped) setFile(dropped);
            }}
            className="flex cursor-pointer flex-col items-center justify-center gap-1 rounded-lg border border-dashed border-border bg-surface-elevated px-4 py-5 text-center text-xs text-muted-foreground transition-colors hover:border-primary/60"
          >
            <Upload className="h-5 w-5 text-primary"/>
            <span className="font-medium text-foreground">Choisir un fichier de l&apos;ordinateur</span>
            <span>ou glisser-déposer ici</span>
            {file && (
              <span data-testid="alignment-filename" className="mt-1 font-medium text-success">{file.name}</span>
            )}
            <input
              ref={inputRef}
              type="file"
              data-testid="alignment-file"
              accept=".landxml,.xml,.dxf,.kml,.kmz,.geojson,.json,.gpx,.csv,.txt"
              onChange={(event) => setFile(event.target.files?.[0] ?? null)}
              className="hidden"
            />
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <label htmlFor="alignment-crs" className="text-xs text-muted-foreground">Système de coordonnées</label>
            <select
              id="alignment-crs"
              data-testid="alignment-crs"
              value={crs}
              onChange={(event) => setCrs(event.target.value)}
              className="h-8 rounded-md border border-border bg-background px-2 text-xs text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
            >
              {CRS_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>{option.label}</option>
              ))}
            </select>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              data-testid="alignment-upload"
              onClick={upload}
              disabled={!file || busy}
              className="inline-flex h-8 items-center gap-2 rounded-md bg-primary px-3 text-xs font-medium text-primary-foreground disabled:opacity-50"
            >
              {busy ? <Loader2 className="h-3.5 w-3.5 animate-spin"/> : <Upload className="h-3.5 w-3.5"/>}
              {busy ? "Import en cours..." : "Importer et analyser"}
            </button>
            <button
              type="button"
              data-testid="alignment-export"
              onClick={exportKml}
              disabled={exporting}
              className="inline-flex h-8 items-center gap-2 rounded-md border border-border px-3 text-xs font-medium text-muted-foreground hover:text-foreground disabled:opacity-50"
            >
              {exporting ? <Loader2 className="h-3.5 w-3.5 animate-spin"/> : <Download className="h-3.5 w-3.5"/>}
              Exporter pour My Maps
            </button>
          </div>

          {error && (
            <p role="alert" className="flex items-center gap-2 rounded-md border border-danger/40 bg-danger/10 px-3 py-2 text-xs text-danger">
              <AlertTriangle className="h-3.5 w-3.5"/>
              {error}
            </p>
          )}

          {result && (
            <div data-testid="alignment-result" role="status" className="rounded-md border border-success/40 bg-success/10 px-3 py-2 text-xs text-foreground">
              <p className="flex items-center gap-2 font-medium text-success">
                <CheckCircle2 className="h-3.5 w-3.5"/>
                Tracé importé (version {result.version})
              </p>
              <p className="mt-1 text-muted-foreground">
                Format {result.format.toUpperCase()} · {result.point_count} points ·{" "}
                <span className="tabular">Longueur {(result.length_m / 1000).toFixed(3)} km</span> · {result.source_crs}
              </p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
