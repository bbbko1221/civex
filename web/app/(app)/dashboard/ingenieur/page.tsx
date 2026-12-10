"use client";

import {Card, CardContent, CardHeader, CardTitle} from "@/components/ui/card";
import {Badge} from "@/components/ui/badge";
import {CheckCircle, Clock, AlertTriangle, Calculator, FolderOpen} from "lucide-react";
import {roleLabels} from "@/lib/rbac";
import {useProject} from "@/components/providers/project-provider";
import {useState} from "react";
import dynamic from "next/dynamic";

const MapViewer = dynamic(() => import("@/components/map-viewer").then((mod) => mod.MapViewer), {
  ssr: false,
  loading: () => (
    <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
      Chargement de la carte...
    </div>
  ),
});

const viewModes = [
  {id: "2d", label: "2D"},
  {id: "3d", label: "3D"},
  {id: "cesium", label: "Cesium"},
  {id: "split", label: "Split"},
];

export default function IngenieurDashboard() {
  const {currentProject} = useProject();
  const [viewMode, setViewMode] = useState<"2d" | "3d" | "cesium" | "split">("cesium");

  const completedSteps = currentProject
    ? Object.values(currentProject.workflow).filter((s) => s.statut === "validé").length
    : 0;
  const pendingSteps = currentProject
    ? Object.values(currentProject.workflow).filter((s) => s.statut === "en_attente" || s.statut === "non_demarre").length
    : 0;
  const inProgressSteps = currentProject
    ? Object.values(currentProject.workflow).filter((s) => s.statut === "en_cours").length
    : 0;

  const stats = currentProject
    ? [
        {title: "En cours", value: `${inProgressSteps}`, icon: Calculator, color: "text-primary"},
        {title: "Validés", value: `${completedSteps}`, icon: CheckCircle, color: "text-success"},
        {title: "En attente", value: `${pendingSteps}`, icon: Clock, color: "text-warning"},
        {title: "Alertes", value: `${currentProject.notifications.length}`, icon: AlertTriangle, color: "text-danger"},
      ]
    : [
        {title: "En cours", value: "0", icon: Calculator, color: "text-primary"},
        {title: "Validés", value: "0", icon: CheckCircle, color: "text-success"},
        {title: "En attente", value: "0", icon: Clock, color: "text-warning"},
        {title: "Alertes", value: "0", icon: AlertTriangle, color: "text-danger"},
      ];

  const taches = currentProject
    ? currentProject.notifications.map((text) => ({text, priorite: "haute" as const, statut: "En cours"}))
    : [];

  const calculs = currentProject
    ? Object.entries(currentProject.workflow)
        .filter(([, s]) => s.statut !== "non_demarre")
        .map(([key, value]) => ({
          nom: key.replace(/_/g, " "),
          type: key.replace(/_/g, " "),
          date: value.dateDebut || "-",
          statut: value.statut,
        }))
    : [];

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-lg font-semibold">Espace Ingénieur</h1>
            <p className="text-xs text-muted-foreground">
              {currentProject ? currentProject.metadata.nom : "Aucun projet sélectionné"}
            </p>
          </div>
          <Badge variant="success">{roleLabels.ingenieur}</Badge>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-6 scrollbar-thin">
        {!currentProject ? (
          <div className="flex h-full flex-col items-center justify-center gap-4 text-center">
            <FolderOpen className="h-9 w-9 text-muted-foreground"/>
            <div>
              <h2 className="text-lg font-semibold">Aucun projet sélectionné</h2>
              <p className="text-sm text-muted-foreground">Créez un nouveau projet ou sélectionnez un projet existant depuis le menu du haut.</p>
            </div>
          </div>
        ) : (
          <>
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
              {stats.map((stat) => (
                <Card key={stat.title} className="border-border bg-surface">
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-xs font-medium text-muted-foreground">{stat.title}</CardTitle>
                    <stat.icon className={`h-4 w-4 ${stat.color}`}/>
                  </CardHeader>
                  <CardContent>
                    <div className={`text-2xl font-bold ${stat.color}`}>{stat.value}</div>
                  </CardContent>
                </Card>
              ))}
            </div>

            <div className="mt-6">
              <Card className="border-border bg-surface min-w-0">
                <CardHeader className="flex flex-row items-center justify-between">
                  <CardTitle>Carte & Vue terrain</CardTitle>
                  <span className="text-xs text-muted-foreground">Mode : SIG & Altimétrie</span>
                </CardHeader>
                <CardContent className="p-0">
                  <div className="relative h-[340px] overflow-hidden">
                    <MapViewer
                      key={currentProject.metadata.id}
                      projectName={currentProject.metadata.nom}
                      projectId={currentProject.metadata.sourceProjectId ?? currentProject.metadata.id}
                      isDemo={currentProject.metadata.isDemo}
                      mode={viewMode}
                      onReady={() => {}}
                      onError={() => {}}
                    />
                    <div className={"absolute right-3 top-3 z-10 flex items-center gap-1 rounded-lg border border-border bg-surface/90 p-1 backdrop-blur transition-opacity duration-300 " + (viewMode === "2d" ? "opacity-0 pointer-events-auto hover:opacity-100" : "opacity-100")}>
                      {viewModes.map((mode) => (
                        <button
                          key={mode.id}
                          type="button"
                          className={"h-7 rounded-md px-2 text-xs transition-colors " + (viewMode === mode.id ? "bg-border text-foreground" : "text-muted-foreground hover:bg-border/60 hover:text-foreground")}
                          onClick={() => setViewMode(mode.id as "2d" | "3d" | "cesium" | "split")}
                        >
                          {mode.label}
                        </button>
                      ))}
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>

            <div className="mt-6 grid gap-6 lg:grid-cols-2">
              <Card className="border-border bg-surface">
                <CardHeader>
                  <CardTitle>Mes tâches</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {taches.length > 0 ? (
                      taches.map((tache, idx) => (
                        <div key={tache.text + idx} className="flex items-center justify-between rounded-lg border border-border bg-surface-elevated p-3">
                          <div>
                            <p className="text-sm font-medium">{tache.text}</p>
                            <Badge variant={tache.statut === "En cours" ? "warning" : tache.statut === "Validé" ? "success" : "default"} className="mt-1">
                              {tache.statut}
                            </Badge>
                          </div>
                          <Badge variant={tache.priorite === "haute" ? "warning" : tache.priorite === "moyenne" ? "default" : "default"}>
                            {tache.priorite}
                          </Badge>
                        </div>
                      ))
                    ) : (
                      <p className="text-sm text-muted-foreground">Aucune tâche en attente</p>
                    )}
                  </div>
                </CardContent>
              </Card>

              <Card className="border-border bg-surface">
                <CardHeader>
                  <CardTitle>Calculs récents</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {calculs.length > 0 ? (
                      calculs.map((calcul, idx) => (
                        <div key={calcul.nom + idx} className="flex items-center justify-between rounded-lg border border-border bg-surface-elevated p-3">
                          <div>
                            <p className="text-sm font-medium">{calcul.nom}</p>
                            <p className="text-xs text-muted-foreground">{calcul.type} - {calcul.date}</p>
                          </div>
                          <Badge variant={calcul.statut === "validé" ? "success" : calcul.statut === "en_cours" ? "warning" : "default"}>
                            {calcul.statut === "validé" ? "Validé" : calcul.statut === "en_cours" ? "En cours" : "En attente"}
                          </Badge>
                        </div>
                      ))
                    ) : (
                      <p className="text-sm text-muted-foreground">Aucun calcul en cours</p>
                    )}
                  </div>
                </CardContent>
              </Card>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
