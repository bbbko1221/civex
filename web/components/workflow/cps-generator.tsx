"use client";

import {useState} from "react";
import {FileText, Loader2, Download, AlertTriangle, CheckCircle2} from "lucide-react";
import {useProject} from "@/components/providers/project-provider";

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000").replace(/\/$/, "");

type CpsResult = {
  filename: string;
  title: string;
  content: string;
  articles: number;
  warning: string;
};

export function CpsGenerator() {
  const {currentProject} = useProject();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<CpsResult | null>(null);
  const [delai, setDelai] = useState("120");

  const projectKey = currentProject?.metadata.sourceProjectId ?? currentProject?.metadata.id ?? "";
  const numericProject = /^\d+$/.test(String(projectKey));

  const generate = async () => {
    if (!numericProject) return;
    setBusy(true);
    setError(null);
    setResult(null);
    try {
      const response = await fetch(`${API_URL}/api/projects/${projectKey}/cps/generate`, {
        method: "POST",
        credentials: "include",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
          maitre_ouvrage: currentProject?.metadata.maitre_ouvrage,
          reference: currentProject?.metadata.reference,
          budget: currentProject?.budget.budgetPrevu,
          delai_jours: Number(delai) || 120,
        }),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || "Génération impossible");
      setResult(data as CpsResult);
      window.dispatchEvent(new CustomEvent("cps-generated"));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Génération impossible");
    } finally {
      setBusy(false);
    }
  };

  const download = () => {
    if (!result) return;
    const blob = new Blob([result.content], {type: "text/plain;charset=utf-8"});
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = result.filename;
    anchor.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="rounded-lg border border-border bg-surface p-4">
      <div className="mb-3 flex items-center gap-2">
        <FileText className="h-4 w-4 text-primary"/>
        <h2 className="text-sm font-semibold">Générer le CPS (simulation locale)</h2>
      </div>
      <p className="mb-3 text-xs text-muted-foreground">
        Produit un Cahier des Prescriptions Spéciales complet à partir du projet et
        d&apos;un modèle marocain, puis l&apos;ajoute à l&apos;assistant documentaire.
        Document à valider par l&apos;ingénieur.
      </p>

      {!numericProject ? (
        <p className="rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-xs text-warning">
          Sélectionnez un projet relié à la base (par exemple le projet de démonstration).
        </p>
      ) : (
        <div className="space-y-3">
          <div className="flex flex-wrap items-end gap-3">
            <label className="flex flex-col gap-1 text-xs text-muted-foreground">
              Délai (jours)
              <input
                type="number"
                min={15}
                max={720}
                value={delai}
                onChange={(event) => setDelai(event.target.value)}
                className="h-8 w-28 rounded-md border border-border bg-background px-2 text-xs text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
              />
            </label>
            <button
              type="button"
              data-testid="cps-generate"
              onClick={generate}
              disabled={busy}
              className="inline-flex h-8 items-center gap-2 rounded-md bg-primary px-3 text-xs font-medium text-primary-foreground disabled:opacity-50"
            >
              {busy ? <Loader2 className="h-3.5 w-3.5 animate-spin"/> : <FileText className="h-3.5 w-3.5"/>}
              {busy ? "Génération..." : "Générer le CPS"}
            </button>
            {result && (
              <button
                type="button"
                data-testid="cps-download"
                onClick={download}
                className="inline-flex h-8 items-center gap-2 rounded-md border border-border px-3 text-xs font-medium text-muted-foreground hover:text-foreground"
              >
                <Download className="h-3.5 w-3.5"/>
                Télécharger (.txt)
              </button>
            )}
          </div>

          {error && (
            <p role="alert" className="flex items-center gap-2 rounded-md border border-danger/40 bg-danger/10 px-3 py-2 text-xs text-danger">
              <AlertTriangle className="h-3.5 w-3.5"/>{error}
            </p>
          )}

          {result && (
            <div className="space-y-2">
              <p data-testid="cps-summary" className="flex items-center gap-2 text-xs text-success">
                <CheckCircle2 className="h-3.5 w-3.5"/>
                {result.articles} article(s) générés · {result.title}
              </p>
              <p className="text-[11px] text-warning">{result.warning}</p>
              <pre
                data-testid="cps-content"
                className="max-h-[55vh] overflow-y-auto whitespace-pre-wrap rounded-md border border-border bg-background p-4 text-[11px] leading-relaxed text-foreground scrollbar-thin"
              >
                {result.content}
              </pre>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
