"use client";

import {useState} from "react";
import {FileSpreadsheet, Loader2, Download, AlertTriangle, CheckCircle2} from "lucide-react";
import {useProject} from "@/components/providers/project-provider";

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

type Summary = {
  total_lignes: number;
  total_estime: number;
  total_propose: number;
  total_recalcule: number;
  erreurs_calcul: number;
  ecarts_quantite: number;
  ecarts_prix_unitaire: number;
  lignes_supplementaires: number;
  lignes_manquantes: number;
};

type Line = {
  numero: string;
  designation: string;
  statut: string;
  mt_estime: number;
  mt_propose: number;
  mt_recalcule: number;
  erreur_arithmetique: boolean;
};

type CompareResult = {summary: Summary; lines: Line[]; report_filename: string; offer_label: string};

const money = (value: number) =>
  `${new Intl.NumberFormat("fr-FR", {maximumFractionDigits: 2}).format(value)} MAD`;

export function BpdeCompare() {
  const {currentProject} = useProject();
  const [bpde, setBpde] = useState<File | null>(null);
  const [offer, setOffer] = useState<File | null>(null);
  const [label, setLabel] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<CompareResult | null>(null);

  const projectKey = currentProject?.metadata.sourceProjectId ?? currentProject?.metadata.id ?? "";
  const numericProject = /^\d+$/.test(String(projectKey));

  const compare = async () => {
    if (!bpde || !offer || !numericProject) return;
    setBusy(true);
    setError(null);
    setResult(null);
    const form = new FormData();
    form.append("bpde", bpde);
    form.append("offer", offer);
    if (label) form.append("offer_label", label);

    try {
      const response = await fetch(`${API_URL}/api/projects/${projectKey}/steps/appel_d_offres/bpde/compare`, {
        method: "POST",
        credentials: "include",
        body: form,
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || "Comparaison impossible");
      setResult(data as CompareResult);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Comparaison impossible");
    } finally {
      setBusy(false);
    }
  };

  const download = async () => {
    if (!result || !numericProject) return;
    try {
      const response = await fetch(
        `${API_URL}/api/projects/${projectKey}/bpde/report/${result.report_filename}`,
        {credentials: "include"},
      );
      if (!response.ok) throw new Error("Rapport indisponible");
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = result.report_filename;
      anchor.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Téléchargement impossible");
    }
  };

  const anomalies = result ? result.lines.filter((line) => line.statut !== "CONFORME") : [];

  return (
    <div className="rounded-lg border border-border bg-surface p-4">
      <div className="mb-3 flex items-center gap-2">
        <FileSpreadsheet className="h-4 w-4 text-primary"/>
        <h3 className="text-sm font-semibold">Contrôle du BPDE et de l&apos;offre</h3>
      </div>
      <p className="mb-3 text-xs text-muted-foreground">
        Recalcule chaque ligne (quantité × prix unitaire), détecte les erreurs
        d&apos;addition, les écarts de quantité/prix et les lignes supplémentaires.
      </p>

      {!numericProject ? (
        <p className="rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-xs text-warning">
          Sélectionnez un projet relié à la base pour comparer un BPDE.
        </p>
      ) : (
        <div className="space-y-3">
          <div className="grid gap-2 sm:grid-cols-2">
            <label className="flex flex-col gap-1 text-xs text-muted-foreground">
              Bordereau (BPDE)
              <input
                type="file"
                data-testid="bpde-file"
                accept=".xlsx,.xls"
                onChange={(event) => setBpde(event.target.files?.[0] ?? null)}
                className="text-xs text-foreground"
              />
            </label>
            <label className="flex flex-col gap-1 text-xs text-muted-foreground">
              Offre de l&apos;entreprise
              <input
                type="file"
                data-testid="offer-file"
                accept=".xlsx,.xls"
                onChange={(event) => setOffer(event.target.files?.[0] ?? null)}
                className="text-xs text-foreground"
              />
            </label>
          </div>

          <input
            type="text"
            value={label}
            onChange={(event) => setLabel(event.target.value)}
            placeholder="Entreprise (optionnel)"
            className="h-8 w-full max-w-xs rounded-md border border-border bg-background px-2 text-xs text-foreground focus:outline-none focus:ring-1 focus:ring-primary"
          />

          <button
            type="button"
            data-testid="bpde-compare"
            onClick={compare}
            disabled={!bpde || !offer || busy}
            className="inline-flex h-8 items-center gap-2 rounded-md bg-primary px-3 text-xs font-medium text-primary-foreground disabled:opacity-50"
          >
            {busy ? <Loader2 className="h-3.5 w-3.5 animate-spin"/> : <FileSpreadsheet className="h-3.5 w-3.5"/>}
            {busy ? "Analyse en cours..." : "Comparer et contrôler"}
          </button>

          {error && (
            <p role="alert" className="flex items-center gap-2 rounded-md border border-danger/40 bg-danger/10 px-3 py-2 text-xs text-danger">
              <AlertTriangle className="h-3.5 w-3.5"/>
              {error}
            </p>
          )}

          {result && (
            <div data-testid="bpde-result" className="space-y-3">
              <div className="grid gap-2 sm:grid-cols-3">
                <div className="rounded-md border border-border bg-surface-elevated p-2 text-xs">
                  <p className="text-muted-foreground">Total estimé</p>
                  <p className="tabular font-semibold">{money(result.summary.total_estime)}</p>
                </div>
                <div className="rounded-md border border-border bg-surface-elevated p-2 text-xs">
                  <p className="text-muted-foreground">Total proposé</p>
                  <p className="tabular font-semibold">{money(result.summary.total_propose)}</p>
                </div>
                <div className="rounded-md border border-border bg-surface-elevated p-2 text-xs">
                  <p className="text-muted-foreground">Total recalculé</p>
                  <p className="tabular font-semibold">{money(result.summary.total_recalcule)}</p>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-3 text-xs">
                <span className="flex items-center gap-1 text-danger">
                  <AlertTriangle className="h-3.5 w-3.5"/>
                  {result.summary.erreurs_calcul} erreur(s) de calcul
                </span>
                <span className="text-warning">{result.summary.ecarts_quantite} écart(s) de quantité</span>
                <span className="text-warning">{result.summary.ecarts_prix_unitaire} écart(s) de prix</span>
                <span className="text-purple">{result.summary.lignes_supplementaires} ligne(s) supplémentaire(s)</span>
                <span className="flex items-center gap-1 text-success">
                  <CheckCircle2 className="h-3.5 w-3.5"/>
                  {result.summary.total_lignes - anomalies.length} conforme(s)
                </span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-xs">
                  <thead>
                    <tr className="text-left text-muted-foreground">
                      <th className="py-1 pe-2">N°</th>
                      <th className="py-1 pe-2">Désignation</th>
                      <th className="py-1 pe-2">Statut</th>
                      <th className="py-1 pe-2 text-right">Montant proposé</th>
                      <th className="py-1 text-right">Recalculé</th>
                    </tr>
                  </thead>
                  <tbody className="tabular">
                    {anomalies.map((line) => (
                      <tr key={line.numero} data-testid="bpde-anomaly" className="border-t border-border/60">
                        <td className="py-1 pe-2">{line.numero}</td>
                        <td className="py-1 pe-2">{line.designation}</td>
                        <td className="py-1 pe-2 text-warning">{line.statut}</td>
                        <td className="py-1 pe-2 text-right">{money(line.mt_propose)}</td>
                        <td className="py-1 text-right">{money(line.mt_recalcule)}</td>
                      </tr>
                    ))}
                    {anomalies.length === 0 && (
                      <tr>
                        <td colSpan={5} className="py-2 text-muted-foreground">Aucune anomalie détectée.</td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>

              <button
                type="button"
                data-testid="bpde-download"
                onClick={download}
                className="inline-flex h-8 items-center gap-2 rounded-md border border-border px-3 text-xs font-medium text-muted-foreground hover:text-foreground"
              >
                <Download className="h-3.5 w-3.5"/>
                Télécharger le rapport Excel
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
