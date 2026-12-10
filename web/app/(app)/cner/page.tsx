"use client";

import {useEffect, useRef, useState} from "react";
import {ExternalLink, Upload, Loader2, Database, AlertTriangle, CheckCircle2} from "lucide-react";

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

type Resource = {key: string; label: string; url: string; requires_login: boolean};
type TrafficRow = {id: number; year: number; road: string; section: string; tmg: number; source: string | null};

export default function CnerPage() {
  const [resources, setResources] = useState<Resource[]>([]);
  const [note, setNote] = useState("");
  const [traffic, setTraffic] = useState<TrafficRow[]>([]);
  const [file, setFile] = useState<File | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement | null>(null);

  const loadTraffic = async () => {
    try {
      const response = await fetch(`${API_URL}/api/cner/traffic`, {credentials: "include"});
      if (response.ok) setTraffic((await response.json()) as TrafficRow[]);
    } catch {
      // backend indisponible
    }
  };

  useEffect(() => {
    (async () => {
      try {
        const response = await fetch(`${API_URL}/api/cner/resources`, {credentials: "include"});
        if (response.ok) {
          const data = await response.json();
          setResources(data.resources ?? []);
          setNote(data.note ?? "");
        }
      } catch {
        // backend indisponible
      }
    })();
    void loadTraffic();
  }, []);

  const importTraffic = async () => {
    if (!file) return;
    setBusy(true);
    setError(null);
    setResult(null);
    const form = new FormData();
    form.append("file", file);
    try {
      const response = await fetch(`${API_URL}/api/cner/traffic/import`, {
        method: "POST",
        credentials: "include",
        body: form,
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || "Import impossible");
      setResult(`${data.imported} ligne(s) ajoutée(s), ${data.updated} mise(s) à jour.`);
      setFile(null);
      if (inputRef.current) inputRef.current.value = "";
      await loadTraffic();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Import impossible");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <h1 className="text-lg font-semibold">Ressources CNER</h1>
        <p className="text-xs text-muted-foreground">Données routières nationales — accès via le portail officiel</p>
      </div>

      <div className="flex-1 overflow-y-auto p-6 scrollbar-thin">
        <div className="grid gap-6 lg:grid-cols-2">
          <section className="rounded-lg border border-border bg-surface p-4">
            <h2 className="mb-3 text-sm font-semibold">Liens officiels</h2>
            {note && <p className="mb-3 rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-xs text-warning">{note}</p>}
            <ul className="space-y-2">
              {resources.map((resource) => (
                <li key={resource.key} className="flex items-center justify-between rounded-md border border-border bg-surface-elevated px-3 py-2 text-sm">
                  <span>{resource.label}{resource.requires_login ? " (authentification)" : ""}</span>
                  <a
                    href={resource.url}
                    target="_blank"
                    rel="noreferrer noopener"
                    className="flex items-center gap-1 text-xs text-primary hover:underline"
                  >
                    Ouvrir <ExternalLink className="h-3 w-3"/>
                  </a>
                </li>
              ))}
              {resources.length === 0 && <li className="text-xs text-muted-foreground">Aucun lien chargé (backend indisponible).</li>}
            </ul>
          </section>

          <section className="rounded-lg border border-border bg-surface p-4">
            <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold">
              <Database className="h-4 w-4 text-primary"/>
              Recueils de trafic importés
            </h2>
            <p className="mb-3 text-xs text-muted-foreground">
              CSV avec les colonnes year, road, section, tmg. Chaque import est à vérifier par un humain.
            </p>
            <div className="flex flex-wrap items-center gap-2">
              <input
                ref={inputRef}
                type="file"
                accept=".csv,.txt"
                data-testid="cner-file"
                onChange={(event) => setFile(event.target.files?.[0] ?? null)}
                className="text-xs text-muted-foreground"
              />
              <button
                type="button"
                data-testid="cner-upload"
                onClick={importTraffic}
                disabled={!file || busy}
                className="inline-flex h-8 items-center gap-2 rounded-md bg-primary px-3 text-xs font-medium text-primary-foreground disabled:opacity-50"
              >
                {busy ? <Loader2 className="h-3.5 w-3.5 animate-spin"/> : <Upload className="h-3.5 w-3.5"/>}
                {busy ? "Import..." : "Importer"}
              </button>
            </div>

            {error && (
              <p role="alert" className="mt-3 flex items-center gap-2 rounded-md border border-danger/40 bg-danger/10 px-3 py-2 text-xs text-danger">
                <AlertTriangle className="h-3.5 w-3.5"/>{error}
              </p>
            )}
            {result && (
              <p data-testid="cner-result" role="status" className="mt-3 flex items-center gap-2 rounded-md border border-success/40 bg-success/10 px-3 py-2 text-xs text-success">
                <CheckCircle2 className="h-3.5 w-3.5"/>{result}
              </p>
            )}

            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="text-left text-muted-foreground">
                    <th className="py-1 pe-2">Année</th>
                    <th className="py-1 pe-2">Route</th>
                    <th className="py-1 pe-2">Section</th>
                    <th className="py-1 text-right">TMG</th>
                  </tr>
                </thead>
                <tbody className="tabular">
                  {traffic.map((row) => (
                    <tr key={row.id} className="border-t border-border/60">
                      <td className="py-1 pe-2">{row.year}</td>
                      <td className="py-1 pe-2">{row.road}</td>
                      <td className="py-1 pe-2">{row.section}</td>
                      <td className="py-1 text-right">{row.tmg.toLocaleString("fr-FR")}</td>
                    </tr>
                  ))}
                  {traffic.length === 0 && (
                    <tr><td colSpan={4} className="py-2 text-muted-foreground">Aucun recueil importé.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
