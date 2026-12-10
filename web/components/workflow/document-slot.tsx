"use client";

import {useRef, useState} from "react";
import {FileText, Upload, Sparkles, MoreHorizontal, Eye, RefreshCw, FileEdit, File, FileSpreadsheet, Search, AlertTriangle, Info} from "lucide-react";
import {Badge} from "@/components/ui/badge";
import {Button} from "@/components/ui/button";

type DocStatus = "missing" | "generating" | "imported" | "generated" | "analyzing" | "conforme" | "conflict";

type DocumentSlotProps = {
  doc: {id: string; label: string; type: string; status: DocStatus; fileName?: string};
  onImport: () => void;
  onGenerate: () => void;
  onAnalyze: () => void;
  onView?: () => void;
  onReplace?: () => void;
  onViewReport?: () => void;
  onImportFile?: (file: File) => void;
};

const statusConfig: Record<DocStatus, {label: string; variant: "default" | "success" | "warning" | "danger" | "purple" | "cyan"; color: string}> = {
  missing: {label: "À fournir", variant: "default", color: "text-warning"},
  generating: {label: "Génération en cours...", variant: "warning", color: "text-warning"},
  imported: {label: "Importé", variant: "cyan", color: "text-info"},
  generated: {label: "Généré", variant: "purple", color: "text-purple"},
  analyzing: {label: "Analyse en cours...", variant: "warning", color: "text-warning"},
  conforme: {label: "Conforme", variant: "success", color: "text-success"},
  conflict: {label: "Conflit détecté", variant: "danger", color: "text-danger"},
};

const docTypeIcons: Record<string, React.ReactNode> = {
  "PDF": <FileText className="h-4 w-4"/>,
  "PDF/DOCX": <FileEdit className="h-4 w-4"/>,
  "DWG/DXF": <File className="h-4 w-4"/>,
  "DWG": <File className="h-4 w-4"/>,
  "DXF": <File className="h-4 w-4"/>,
  "XLSX": <FileSpreadsheet className="h-4 w-4"/>,
  "CSV": <FileSpreadsheet className="h-4 w-4"/>,
  "TXT": <FileText className="h-4 w-4"/>,
};

export function DocumentSlot({doc, onImport, onGenerate, onAnalyze, onView, onReplace, onViewReport, onImportFile}: DocumentSlotProps) {
  const status = statusConfig[doc.status] || {label: "Inconnu", variant: "default" as const, color: "text-muted-foreground"};
  const icon = docTypeIcons[doc.type] || <FileText className="h-4 w-4"/>;
  const [note, setNote] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  return (
    <div>
      <div className={"flex items-center gap-3 rounded-md border bg-surface-elevated px-3 py-2 " + (doc.status === "conflict" ? "border-danger/50" : doc.status === "conforme" ? "border-success/50" : "border-border")}>
        <span className={status.color}>{icon}</span>
        <div className="flex-1 min-w-0">
          <p className="text-xs font-medium truncate">{doc.fileName || doc.label}</p>
          <p className="text-[10px] text-muted-foreground">{doc.type}</p>
        </div>
        <Badge variant={status.variant} className="text-[10px] shrink-0">{status.label}</Badge>
        <div className="flex items-center gap-1 shrink-0">
          {doc.status === "missing" && (
            <>
              <Button
                variant="ghost"
                size="sm"
                className="h-7 text-xs px-2"
                onClick={() => (onImportFile ? fileRef.current?.click() : onImport())}
                title="Importer un fichier depuis l'ordinateur"
              >
                <Upload className="h-3 w-3 me-1"/>
                Importer
              </Button>
              <input
                ref={fileRef}
                type="file"
                className="hidden"
                data-testid={`doc-file-${doc.id}`}
                onChange={(event) => {
                  const selected = event.target.files?.[0];
                  if (selected && onImportFile) onImportFile(selected);
                  event.target.value = "";
                }}
              />
              <Button variant="ghost" size="sm" className="h-7 text-xs px-2" onClick={onGenerate} title="Générer par IA">
                <Sparkles className="h-3 w-3 me-1"/>
                Générer (IA)
              </Button>
            </>
          )}
          {(doc.status === "imported" || doc.status === "generated") && (
            <>
              <Button variant="ghost" size="sm" className="h-7 text-xs px-2" onClick={onAnalyze} title="Analyser la concordance">
                <Search className="h-3 w-3 me-1"/>
                Analyser
              </Button>
              <Button variant="ghost" size="sm" className="h-7 w-7 p-0" onClick={onView} title="Voir">
                <Eye className="h-3.5 w-3.5"/>
              </Button>
              <Button variant="ghost" size="sm" className="h-7 w-7 p-0" onClick={onReplace} title="Remplacer">
                <RefreshCw className="h-3.5 w-3.5"/>
              </Button>
            </>
          )}
          {doc.status === "conforme" && (
            <Button
              variant="ghost"
              size="sm"
              className="h-7 text-xs px-2"
              onClick={() => {
                setNote(`Rapport de conformité : ${doc.label}`);
                onViewReport?.();
              }}
            >
              <Info className="h-3 w-3 me-1"/>
              Rapport
            </Button>
          )}
          {doc.status === "conflict" && (
            <Button
              variant="ghost"
              size="sm"
              className="h-7 text-xs px-2 text-danger"
              onClick={() => setNote(`Conflit détecté : ${doc.label}`)}
            >
              <AlertTriangle className="h-3 w-3 me-1"/>
              Voir conflit
            </Button>
          )}
          <Button variant="ghost" size="sm" className="h-7 w-7 p-0" title="Plus d'options">
            <MoreHorizontal className="h-3.5 w-3.5"/>
          </Button>
        </div>
      </div>
      {note && (
        <p role="status" className="mt-1 px-1 text-[10px] text-muted-foreground">{note}</p>
      )}
    </div>
  );
}
