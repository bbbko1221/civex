"use client";

import {Card, CardContent, CardHeader, CardTitle} from "@/components/ui/card";
import {Badge} from "@/components/ui/badge";
import Link from "next/link";
import {useProject} from "@/components/providers/project-provider";

const phases = [
  {
    title: "Études & Topographie",
    steps: [
      {num: "1", label: "Études préliminaires", slug: "etudes-preliminaires", status: "validé", service: "Direction"},
      {num: "2", label: "Topographie", slug: "topographie", status: "validé", service: "Service Infra"},
    ],
  },
  {
    title: "Conception Géométrique",
    steps: [
      {num: "3", label: "Tracé en plan", slug: "trace-en-plan", status: "en_cours", service: "Service Études"},
      {num: "4", label: "Profil en long", slug: "profil-en-long", status: "en_cours", service: "Service Études"},
      {num: "5", label: "Profil en travers", slug: "profil-en-travers", status: "en_cours", service: "Service Études"},
    ],
  },
  {
    title: "Cubatures & Métrés",
    steps: [
      {num: "6", label: "Cubatures & Métrés", slug: "cubatures-metres", status: "en_attente", service: "Service Infra"},
    ],
  },
  {
    title: "Marchés & Exécution",
    steps: [
      {num: "7", label: "Estimation & Devis", slug: "estimation-devis", status: "en_attente", service: "Service Marché"},
      {num: "8", label: "Appel d'offres", slug: "appel-d-offres", status: "non_demarre", service: "Service Marché"},
      {num: "9", label: "Exécution & Suivi", slug: "execution-suivi", status: "non_demarre", service: "Service Infra"},
      {num: "10", label: "Réception & Clôture", slug: "reception-cloture", status: "non_demarre", service: "Direction"},
    ],
  },
];

const statusStyles: Record<string, {bg: string; text: string; border: string}> = {
  validé: {bg: "bg-success/10", text: "text-success", border: "border-success/30"},
  en_cours: {bg: "bg-warning/10", text: "text-warning", border: "border-warning/30"},
  en_attente: {bg: "bg-purple/10", text: "text-purple", border: "border-purple/30"},
  non_demarre: {bg: "bg-muted/10", text: "text-muted-foreground", border: "border-border"},
};

const serviceVariant = (service: string): "default" | "success" | "warning" | "purple" | "cyan" => {
  if (service.includes("Marché")) return "cyan";
  if (service.includes("Études")) return "success";
  if (service.includes("Infra")) return "warning";
  if (service.includes("Direction")) return "purple";
  return "default";
};

export default function WorkflowPage() {
  const {currentProject} = useProject();

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <h1 className="text-lg font-semibold">Flux de travail</h1>
        <p className="text-xs text-muted-foreground">
          {currentProject ? currentProject.metadata.nom : "Aucun projet sélectionné"}
        </p>
      </div>

      <div className="flex-1 overflow-y-auto p-6 scrollbar-thin">
        <div className="space-y-6">
          {phases.map((phase) => (
            <Card key={phase.title} className="border-border bg-surface">
              <CardHeader>
                <CardTitle>{phase.title}</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-2">
                  {phase.steps.map((step, idx) => {
                    const style = statusStyles[step.status];
                    const isLast = idx === phase.steps.length - 1;
                    return (
                      <Link key={step.num} href={`/workflow/etape/${step.slug}`} className="flex flex-1 items-center gap-2 no-underline">
                        <div className="flex flex-col items-center gap-1">
                          <div
                            className={`flex h-10 w-10 items-center justify-center rounded-lg border ${style.border} ${style.bg}`}>
                            <span className={`text-sm font-bold ${style.text}`}>{step.num}</span>
                          </div>
                          <span className="text-[11px] text-muted-foreground text-center leading-tight hover:text-foreground">{step.label}</span>
                          <Badge variant={serviceVariant(step.service)} className="text-[10px]">
                            {step.service}
                          </Badge>
                        </div>
                        {!isLast && (
                          <div className="mb-6 h-0.5 flex-1 bg-border"/>
                        )}
                      </Link>
                    );
                  })}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
}
