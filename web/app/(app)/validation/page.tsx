"use client";

import {Card, CardContent, CardHeader, CardTitle} from "@/components/ui/card";
import {Badge} from "@/components/ui/badge";
import {useProject} from "@/components/providers/project-provider";

const milestones = [
  {name: "Études préliminaires", status: "Validé", variant: "success" as const, action: null},
  {name: "Topographie", status: "Validé", variant: "success" as const, action: null},
  {name: "Tracé en plan", status: "En cours", variant: "warning" as const, action: "Valider la variante retenue"},
  {name: "Profil en long", status: "En cours", variant: "warning" as const, action: "Valider les pentes"},
  {name: "Profil en travers", status: "En cours", variant: "warning" as const, action: "Valider la largeur de chaussée"},
  {name: "Cubatures & Métrés", status: "En attente", variant: "default" as const, action: null},
  {name: "Estimation & Devis", status: "En attente", variant: "default" as const, action: null},
  {name: "Appel d'offres", status: "Non démarré", variant: "default" as const, action: null},
  {name: "Exécution & Suivi", status: "Non démarré", variant: "default" as const, action: null},
  {name: "Réception & Clôture", status: "Non démarré", variant: "default" as const, action: null},
];

export default function ValidationPage() {
  const {currentProject} = useProject();

  const pending = milestones.filter((m) => m.action);

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <h1 className="text-lg font-semibold">Validation & Jalons</h1>
        <p className="text-xs text-muted-foreground">
          {currentProject ? currentProject.metadata.nom : "Aucun projet sélectionné"}
        </p>
      </div>

      <div className="flex-1 overflow-y-auto p-6 scrollbar-thin">
        <div className="mb-6 rounded-lg border border-border bg-surface p-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold">Actions prioritaires</h2>
              <p className="text-xs text-muted-foreground">{pending.length} validation(s) en attente</p>
            </div>
          </div>
          <div className="mt-4 grid grid-cols-3 gap-4">
            {pending.map((item) => (
              <div key={item.name} className="rounded-lg border border-border bg-surface-elevated p-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium">{item.name}</span>
                  <Badge variant={item.variant}>{item.status}</Badge>
                </div>
                <p className="mt-2 text-xs text-muted-foreground">{item.action}</p>
                <button className="mt-3 w-full rounded-md bg-primary px-3 py-1.5 text-xs font-medium text-primary-foreground hover:bg-primary/90">
                  Valider
                </button>
              </div>
            ))}
          </div>
        </div>

        <Card className="border-border bg-surface">
          <CardHeader>
            <CardTitle>Tous les jalons</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {milestones.map((item) => (
                <div key={item.name} className="flex items-center justify-between rounded-lg border border-border bg-surface-elevated p-3">
                  <span className="text-sm">{item.name}</span>
                  <div className="flex items-center gap-3">
                    {item.action && <span className="text-xs text-muted-foreground">{item.action}</span>}
                    <Badge variant={item.variant}>{item.status}</Badge>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
