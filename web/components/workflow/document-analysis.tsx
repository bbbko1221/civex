"use client";

import {useState} from "react";
import {Card, CardContent, CardHeader, CardTitle} from "@/components/ui/card";
import {Badge} from "@/components/ui/badge";
import {Button} from "@/components/ui/button";
import {Tabs, TabsContent, TabsList, TabsTrigger} from "@/components/ui/tabs";
import {Upload, FileText, Wand2, Search, CheckCircle, XCircle, AlertCircle, Loader2} from "lucide-react";

type AnalysisStatus = "idle" | "analyzing" | "coherent" | "incoherent" | "partial";

type AnalysisResult = {
  status: AnalysisStatus;
  score: number;
  documentType: string;
  extractedData: Record<string, string>;
  issues: string[];
  recommendations: string[];
  summary: string;
};

type DocumentAnalysisProps = {
  documentName?: string;
  documentType?: string;
  onAnalysisComplete?: (result: AnalysisResult) => void;
};

const simulateAnalysis = (docName: string, docType: string): AnalysisResult => {
  const isPdf = docName.toLowerCase().includes(".pdf");
  const isDxf = docName.toLowerCase().includes(".dxf") || docName.toLowerCase().includes(".dwg");
  const isDocx = docName.toLowerCase().includes(".docx");
  const isXlsx = docName.toLowerCase().includes(".xlsx");

  const result: AnalysisResult = {
    status: "coherent",
    score: 85 + Math.floor(Math.random() * 15),
    documentType: docType || (isPdf ? "PDF" : isDxf ? "DWG/DXF" : isDocx ? "DOCX" : isXlsx ? "XLSX" : "Inconnu"),
    extractedData: {},
    issues: [],
    recommendations: [],
    summary: "",
  };

  if (isPdf || docType === "CCTP" || docType === "RC" || docType === "CPS") {
    result.extractedData = {
      "Type document": docType || "CCTP",
      "Nombre de pages": String(15 + Math.floor(Math.random() * 30)),
      "Date document": "2026-05-15",
      "Maitre d'ouvrage": "Ministère de l'Équipement",
      "Montant estimé": `${(10 + Math.random() * 5).toFixed(1)}M DH`,
    };
    result.summary = "Document contractuel complet et conforme aux normes.";
    if (Math.random() > 0.7) {
      result.issues.push("Clause 12.3 : délais de pénalités non spécifiés");
      result.score -= 15;
    }
  } else if (isDxf || docType === "Plan" || docType === "Tracé") {
    result.extractedData = {
      "Type document": "Plan technique",
      "Format": "DXF/DWG",
      "Nombre de couches": String(5 + Math.floor(Math.random() * 10)),
      "Échelle": "1:1000",
      "Système coordonnées": "Lambert zone II",
    };
    result.summary = "Plan technique complet avec toutes les couches nécessaires.";
    if (Math.random() > 0.7) {
      result.issues.push("Couche 'courbes de niveau' manquante");
      result.score -= 10;
    }
  } else {
    result.extractedData = {
      "Type document": docName.split(".").pop()?.toUpperCase() || "Inconnu",
      "Taille": `${(1 + Math.random() * 5).toFixed(1)} MB`,
    };
    result.summary = "Document analysé avec succès.";
  }

  result.status = result.score >= 80 ? "coherent" : result.score >= 50 ? "partial" : "incoherent";
  if (result.issues.length > 0) {
    result.recommendations.push("Vérifier les points signalés avant validation");
    result.recommendations.push("Compléter les informations manquantes");
  }

  return result;
};

export function DocumentAnalysis({documentName, documentType, onAnalysisComplete}: DocumentAnalysisProps) {
  const [activeTab, setActiveTab] = useState<"upload" | "generate">("upload");
  const [fileName, setFileName] = useState(documentName || "");
  const [analysisStatus, setAnalysisStatus] = useState<AnalysisStatus>("idle");
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [generatedContent, setGeneratedContent] = useState("");

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setFileName(file.name);
    }
  };

  const handleAnalyze = () => {
    if (!fileName && activeTab === "upload") return;
    if (!generatedContent && activeTab === "generate") return;

    setAnalysisStatus("analyzing");
    setTimeout(() => {
      const docName = activeTab === "upload" ? fileName : "document-genere.pdf";
      const analysisResult = simulateAnalysis(docName, documentType || "");
      setResult(analysisResult);
      setAnalysisStatus(analysisResult.status);
      onAnalysisComplete?.(analysisResult);
    }, 2000);
  };

  const statusConfig = {
    idle: {label: "En attente", color: "text-muted-foreground", icon: <Search className="h-4 w-4"/>},
    analyzing: {label: "Analyse en cours...", color: "text-warning", icon: <Loader2 className="h-4 w-4 animate-spin"/>},
    coherent: {label: "Cohérent", color: "text-success", icon: <CheckCircle className="h-4 w-4"/>},
    incoherent: {label: "Incohérent", color: "text-danger", icon: <XCircle className="h-4 w-4"/>},
    partial: {label: "Partiel", color: "text-warning", icon: <AlertCircle className="h-4 w-4"/>},
  };

  const currentStatus = statusConfig[analysisStatus];

  return (
    <Card className="border-border bg-surface">
      <CardHeader>
        <CardTitle className="text-sm flex items-center gap-2">
          <Search className="h-4 w-4"/>
          Analyse Documentaire (OCR + LLM Vision)
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <Tabs value={activeTab} onValueChange={(v) => setActiveTab(v as "upload" | "generate")}>
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="upload" className="gap-2">
              <Upload className="h-3.5 w-3.5"/>
              Insérer
            </TabsTrigger>
            <TabsTrigger value="generate" className="gap-2">
              <Wand2 className="h-3.5 w-3.5"/>
              Générer
            </TabsTrigger>
          </TabsList>

          <TabsContent value="upload" className="space-y-3">
            <div className="rounded-md border border-dashed border-border p-4 text-center">
              <input
                type="file"
                id="doc-upload"
                className="hidden"
                accept=".pdf,.docx,.xlsx,.dxf,.dwg,.csv,.txt"
                onChange={handleFileUpload}
              />
              <label htmlFor="doc-upload" className="cursor-pointer">
                <Upload className="mx-auto h-8 w-8 text-muted-foreground"/>
                <p className="mt-2 text-xs text-muted-foreground">
                  {fileName || "Cliquez pour sélectionner un fichier"}
                </p>
                <p className="text-[10px] text-muted-foreground">
                  PDF, DOCX, XLSX, DXF, DWG, CSV, TXT
                </p>
              </label>
            </div>
          </TabsContent>

          <TabsContent value="generate" className="space-y-3">
            <div className="space-y-2">
              <label className="text-xs font-medium">Type de document à générer</label>
              <select
                className="w-full rounded-md border border-border bg-transparent px-3 py-2 text-sm"
                value={generatedContent}
                onChange={(e) => setGeneratedContent(e.target.value)}
              >
                <option value="">Sélectionner...</option>
                <option value="CCTP">CCTP - Cahier des Clauses Techniques Particulières</option>
                <option value="RC">RC - Règlement de Consultation</option>
                <option value="CPS">CPS - Cahier des Prescriptions Spéciales</option>
                <option value="DQE">DQE - Devis Quantitatif Estimatif</option>
                <option value="MTR">Mémoire Technique Répondu</option>
              </select>
            </div>
            {generatedContent && (
              <div className="rounded-md border border-border bg-surface-elevated p-3">
                <p className="text-xs font-medium mb-1">Aperçu du template :</p>
                <p className="text-[10px] text-muted-foreground">
                  Template {generatedContent} pré-rempli avec les données du projet. Prêt pour génération IA.
                </p>
              </div>
            )}
          </TabsContent>
        </Tabs>

        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            {currentStatus.icon}
            <span className={`text-xs font-medium ${currentStatus.color}`}>{currentStatus.label}</span>
            {result && <span className="text-xs text-muted-foreground">Score: {result.score}/100</span>}
          </div>
          <Button
            size="sm"
            className="h-7 text-xs gap-1"
            onClick={handleAnalyze}
            disabled={analysisStatus === "analyzing" || (activeTab === "upload" && !fileName) || (activeTab === "generate" && !generatedContent)}
          >
            {analysisStatus === "analyzing" ? <Loader2 className="h-3 w-3 animate-spin"/> : <Search className="h-3 w-3"/>}
            Analyser
          </Button>
        </div>

        {result && (
          <div className="rounded-md border border-border bg-surface-elevated p-3 space-y-2">
            <div className="flex items-center justify-between">
              <Badge variant={result.status === "coherent" ? "success" : result.status === "partial" ? "warning" : "danger"}>
                {result.documentType}
              </Badge>
              <span className="text-xs text-muted-foreground">{result.score}/100</span>
            </div>
            <p className="text-xs">{result.summary}</p>

            {Object.keys(result.extractedData).length > 0 && (
              <div className="space-y-1">
                <p className="text-[10px] font-medium text-muted-foreground">Données extraites :</p>
                {Object.entries(result.extractedData).map(([key, value]) => (
                  <div key={key} className="flex justify-between text-[11px]">
                    <span className="text-muted-foreground">{key} :</span>
                    <span>{value}</span>
                  </div>
                ))}
              </div>
            )}

            {result.issues.length > 0 && (
              <div className="space-y-1">
                <p className="text-[10px] font-medium text-danger">Problèmes détectés :</p>
                {result.issues.map((issue, idx) => (
                  <p key={issue + idx} className="text-[11px] text-danger flex items-start gap-1">
                    <span className="mt-0.5">•</span>
                    <span>{issue}</span>
                  </p>
                ))}
              </div>
            )}

            {result.recommendations.length > 0 && (
              <div className="space-y-1">
                <p className="text-[10px] font-medium text-muted-foreground">Recommandations :</p>
                {result.recommendations.map((rec, idx) => (
                  <p key={rec + idx} className="text-[11px] text-muted-foreground flex items-start gap-1">
                    <span className="mt-0.5">•</span>
                    <span>{rec}</span>
                  </p>
                ))}
              </div>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
