"use client";

import {Card, CardContent, CardHeader, CardTitle} from "@/components/ui/card";
import {Badge} from "@/components/ui/badge";
import {CheckCircle, Clock, AlertTriangle, Users, FolderOpen} from "lucide-react";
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

export default function CDPDashboard() {
  const {currentProject} = useProject();
  const [viewMode, setViewMode] = useState<"2d" | "3d" | "cesium" | "split">("cesium");

  const completedSteps = currentProject
    ? Object.values(currentProject.workflow).filter((s) => s.statut === "validé").length
    : 0;
  const pendingSteps = currentProject
    ? Object.values(currentProject.workflow).filter((s) => s.statut === "en_attente" || s.statut === "non_demarre").length
    : 0;

  const stats = currentProject
    ? [
        {title: "Projet", value: currentProject.metadata.nom.substring(0, 15) + "...", icon: Users, color: "text-primary"},
        {title: "Jalons validés", value: `${completedSteps}`, icon: CheckCircle, color: "text-success"},
        {title: "En attente", value: `${pendingSteps}`, icon: Clock, color: "text-warning"},
        {title: "Alertes", value: `${currentProject.notifications.length}`, icon: AlertTriangle, color: "text-danger"},
      ]
    : [
        {title: "Projet", value: "-", icon: Users, color: "text-primary"},
        {title: "Jalons validés", value: "0", icon: CheckCircle, color: "text-success"},
        {title: "En attente", value: "0", icon: Clock, color: "text-warning"},
        {title: "Alertes", value: "0", icon: AlertTriangle, color: "text-danger"},
      ];

  const projets = currentProject
    ? [
        {
          name: currentProject.metadata.nom,
          status: currentProject.metadata.statut === "validé" ? "Validé" : "En cours",
          avancement: `${currentProject.metadata.avancement}%`,
          etape: Object.entries(currentProject.workflow).find(([, s]) => s.statut === "en_cours")?.[0]?.replace("_", " ") || "Aucune",
        },
      ]
    : [];

  const taches = currentProject
    ? currentProject.notifications.map((text) => ({text, priorite: "haute" as const, projet: currentProject.metadata.nom}))
    : [];

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-lg font-semibold">Portefeuille Projets</h1>
            <p className="text-xs text-muted-foreground">
              {currentProject ? currentProject.metadata.nom : "Aucun projet sélectionné"}
            </p>
          </div>
          <Badge variant="default">{roleLabels.cdp}</Badge>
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
                  <CardTitle>Projet actif</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {projets.map((projet) => (
                      <div key={projet.name} className="flex items-center justify-between rounded-lg border border-border bg-surface-elevated p-3">
                        <div>
                          <p className="text-sm font-medium">{projet.name}</p>
                          <p className="text-xs text-muted-foreground">Étape: {projet.etape}</p>
                        </div>
                        <div className="text-right">
                          <Badge variant={projet.status === "Validé" ? "success" : "warning"}>{projet.status}</Badge>
                          <p className="text-xs text-muted-foreground">{projet.avancement}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>

              <Card className="border-border bg-surface">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <AlertTriangle className="h-4 w-4 text-warning"/>
                    Tâches à valider
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    {taches.length > 0 ? (
                      taches.map((tache, idx) => (
                        <div key={tache.text + idx} className="flex items-start justify-between rounded-lg border border-border bg-surface-elevated p-3">
                          <div>
                            <p className="text-sm font-medium">{tache.text}</p>
                            <p className="text-xs text-muted-foreground">{tache.projet}</p>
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
            </div>
          </>
        )}
      </div>
    </div>
  );
}
