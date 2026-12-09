"use client";

import {Card, CardContent, CardHeader, CardTitle, CardDescription} from "@/components/ui/card";
import {Badge} from "@/components/ui/badge";
import {TrendingUp, AlertTriangle, FileText, DollarSign, MousePointer2, Hand, ZoomIn, Layers, Users, Circle, Clock, Activity, ChevronDown, ChevronRight} from "lucide-react";
import {roleLabels} from "@/lib/rbac";
import {useProject} from "@/components/providers/project-provider";
import {useDatabase} from "@/lib/database-context";
import {useSettings} from "@/lib/settings-context";
import {useState, useEffect} from "react";
import dynamic from "next/dynamic";

const MapViewer = dynamic(() => import("@/components/map-viewer").then((mod) => mod.MapViewer), {
  ssr: false,
  loading: () => (
    <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
      Chargement de la carte...
    </div>
  ),
});

const mapTools = [
  {id: "navigate", label: "Souris", icon: MousePointer2},
  {id: "measure", label: "Mesurer", icon: Hand},
  {id: "area", label: "Surface", icon: ZoomIn},
  {id: "annotate", label: "Annoter", icon: Layers},
];

const viewModes = [
  {id: "2d", label: "2D"},
  {id: "3d", label: "3D"},
  {id: "cesium", label: "Cesium"},
  {id: "split", label: "Split"},
];

export default function CEODashboard() {
  const {currentProject} = useProject();
  const {users, activities, isConnected, lastSync} = useDatabase();
  const {settings} = useSettings();
  const [viewMode, setViewMode] = useState<"2d" | "3d" | "cesium" | "split">(settings.mapDefaultView);
  const [activeTool, setActiveTool] = useState<"navigate" | "measure" | "area" | "leveling" | "annotate" | "profile" | "volume" | "dtm" | "altitude">("navigate");
  const [expandedUser, setExpandedUser] = useState<string | null>(null);
  const [showAllUsers, setShowAllUsers] = useState(false);

  useEffect(() => {
    const handler = (e: Event) => {
      const tool = (e as CustomEvent).detail?.tool;
      if (tool) {
        setActiveTool(tool);
      }
    };
    window.addEventListener("cesium-tool-change", handler);
    return () => {
      window.removeEventListener("cesium-tool-change", handler);
    };
  }, []);

  const onlineUsers = users.filter((u) => u.isOnline);
  const offlineUsers = users.filter((u) => !u.isOnline);
  const displayedUsers = showAllUsers ? users : users.slice(0, 4);

  const stats = currentProject
    ? [
        {title: "Statut", value: currentProject.metadata.statut.replace("_", " "), icon: FileText, color: "text-primary"},
        {title: "Avancement", value: `${currentProject.metadata.avancement}%`, icon: TrendingUp, color: "text-success"},
        {title: "Budget prévu", value: `${(currentProject.budget.budgetPrevu / 1000000).toFixed(1)}M MAD`, icon: DollarSign, color: "text-cyan"},
        {title: "Alertes", value: `${currentProject.notifications.length}`, icon: AlertTriangle, color: "text-warning"},
      ]
    : [
        {title: "Statut", value: "-", icon: FileText, color: "text-primary"},
        {title: "Avancement", value: "0%", icon: TrendingUp, color: "text-success"},
        {title: "Budget prévu", value: "0M MAD", icon: DollarSign, color: "text-cyan"},
        {title: "Alertes", value: "0", icon: AlertTriangle, color: "text-warning"},
      ];

  const projets = currentProject
    ? [
        {
          name: currentProject.metadata.nom,
          status: currentProject.metadata.statut === "validé" ? "Validé" : "En cours",
          avancement: `${currentProject.metadata.avancement}%`,
          budget: `${(currentProject.budget.budgetPrevu / 1000000).toFixed(1)}M MAD`,
        },
      ]
    : [];

  const alerts = currentProject
    ? currentProject.notifications.map((text) => ({text, severity: "high" as const}))
    : [];

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-lg font-semibold">Dashboard Macro</h1>
            <p className="text-xs text-muted-foreground">
              {currentProject ? currentProject.metadata.nom : "Aucun projet sélectionné"}
            </p>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-1.5 rounded-md border border-border bg-surface-elevated px-2.5 py-1" title={"Base de données — Dernière sync: " + lastSync}>
              <div className={"h-2 w-2 rounded-full " + (isConnected ? "bg-success animate-pulse" : "bg-danger")}/>
              <span className={"text-xs " + (isConnected ? "text-success" : "text-danger")}>DB</span>
            </div>
            <div className="flex items-center gap-1.5 rounded-md border border-border bg-surface-elevated px-2.5 py-1">
              <div className="h-2 w-2 rounded-full bg-success animate-pulse"/>
              <span className="text-xs text-success">{onlineUsers.length} en ligne</span>
            </div>
            <Badge variant="purple">{roleLabels.ceo}</Badge>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-6 scrollbar-thin">
        {!currentProject ? (
          <div className="flex h-full flex-col items-center justify-center gap-4 text-center">
            <div className="text-4xl">📁</div>
            <div>
              <h2 className="text-lg font-semibold">Aucun projet sélectionné</h2>
              <p className="text-sm text-muted-foreground">Créez un nouveau projet ou sélectionnez un projet existant depuis le menu du haut.</p>
            </div>
          </div>
        ) : (
          <div>
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
              {stats.map((stat) => {
                const Icon = stat.icon;
                return (
                  <Card key={stat.title} className="border-border bg-surface">
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                      <CardTitle className="text-xs font-medium text-muted-foreground">{stat.title}</CardTitle>
                      <Icon className={"h-4 w-4 " + stat.color}/>
                    </CardHeader>
                    <CardContent>
                      <div className={"text-2xl font-bold " + stat.color}>{stat.value}</div>
                    </CardContent>
                  </Card>
                );
              })}
            </div>

            <div className="mt-6">
              <Card className="border-border bg-surface min-w-0">
                <CardHeader className="flex flex-row items-center justify-between">
                  <CardTitle>Carte & Vue terrain</CardTitle>
                  <span className="text-xs text-muted-foreground">Mode : SIG & Altimétrie</span>
                </CardHeader>
                <CardContent className="p-0">
                  <div className="relative h-[300px] overflow-hidden">
                    <MapViewer
                      projectName={currentProject.metadata.nom}
                      mode={viewMode}
                      activeTool={activeTool}
                      onReady={() => {}}
                      onError={() => {}}
                    />
                    <div className="absolute bottom-3 left-1/2 z-10 flex -translate-x-1/2 items-center gap-1 rounded-lg border border-border bg-surface/90 p-1 backdrop-blur">
                      {mapTools.map((tool) => (
                        <button
                          key={tool.id}
                          type="button"
                          className={"flex h-8 w-8 items-center justify-center rounded-md text-xs transition-colors " + (activeTool === tool.id ? "bg-border text-foreground" : "text-muted-foreground hover:bg-border/60 hover:text-foreground")}
                          onClick={() => setActiveTool(tool.id as "navigate" | "measure" | "area" | "leveling" | "annotate" | "profile" | "volume" | "dtm" | "altitude")}
                          title={tool.label}
                        >
                          <tool.icon className="h-4 w-4"/>
                        </button>
                      ))}
                    </div>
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
                  <CardTitle className="flex items-center gap-2">
                    <Users className="h-4 w-4 text-primary"/>
                    Utilisateurs
                  </CardTitle>
                  <CardDescription>{onlineUsers.length} en ligne · {offlineUsers.length} hors ligne</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-2">
                    {displayedUsers.map((user) => {
                      const isExpanded = expandedUser === user.id;
                      const userActivities = activities.filter((a) => a.userId === user.id).slice(0, 5);
                      return (
                        <div key={user.id} className={"rounded-lg border bg-surface-elevated transition-colors " + (user.isOnline ? "border-border" : "border-border/50 opacity-70")}>
                          <div className="flex items-center gap-3 p-3">
                            <div className="relative">
                              <div className="flex h-9 w-9 items-center justify-center rounded-full bg-primary/10 text-xs font-bold text-primary">
                                {user.avatar}
                              </div>
                              <div className={"absolute -bottom-0.5 -right-0.5 h-3 w-3 rounded-full border-2 border-surface-elevated " + (user.isOnline ? "bg-success" : "bg-muted-foreground")}/>
                            </div>
                            <div className="flex-1 min-w-0">
                              <div className="flex items-center gap-2">
                                <span className="text-sm font-medium truncate">{user.name}</span>
                                <Badge variant={user.role === "ceo" ? "purple" : user.role === "ingenieur" ? "success" : user.role === "technicien" ? "warning" : user.role === "service_marche" ? "cyan" : "default"} className="text-[10px]">
                                  {roleLabels[user.role]}
                                </Badge>
                              </div>
                              <p className="text-xs text-muted-foreground truncate">{user.lastAction}</p>
                            </div>
                            <div className="text-right shrink-0">
                              <p className="text-[10px] text-muted-foreground">{user.lastActive}</p>
                              <p className="text-[10px] text-muted-foreground">{user.actionsCount} actions</p>
                            </div>
                            <button
                              onClick={() => setExpandedUser(isExpanded ? null : user.id)}
                              className="text-muted-foreground hover:text-foreground"
                            >
                              {isExpanded ? <ChevronDown className="h-4 w-4"/> : <ChevronRight className="h-4 w-4"/>}
                            </button>
                          </div>
                          {isExpanded && (
                            <div className="border-t border-border px-3 py-3">
                              <div className="flex items-center justify-between mb-2">
                                <p className="text-xs font-medium">Activité récente</p>
                                <span className="text-[10px] text-muted-foreground">{user.department}</span>
                              </div>
                              <div className="space-y-1.5">
                                {userActivities.length > 0 ? userActivities.map((action) => (
                                  <div key={action.id} className="flex items-center gap-2 text-xs">
                                    <span className="w-10 text-[10px] font-mono text-muted-foreground">{new Date(action.timestamp).toLocaleTimeString("fr-FR", {hour: "2-digit", minute: "2-digit"})}</span>
                                    <Activity className="h-3 w-3 text-primary shrink-0"/>
                                    <span className="text-muted-foreground truncate">{action.action}</span>
                                  </div>
                                )) : (
                                  <p className="text-[10px] text-muted-foreground">Aucune activité récente</p>
                                )}
                              </div>
                              <div className="mt-3 pt-2 border-t border-border/50 flex items-center gap-2 text-[10px] text-muted-foreground">
                                <span>{user.email}</span>
                                {user.phone && <span>· {user.phone}</span>}
                              </div>
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                  {users.length > 4 && (
                    <button
                      onClick={() => setShowAllUsers(!showAllUsers)}
                      className="mt-3 w-full rounded-md border border-border py-2 text-xs text-muted-foreground hover:text-foreground transition-colors"
                    >
                      {showAllUsers ? "Voir moins" : `Voir tous (${users.length})`}
                    </button>
                  )}
                </CardContent>
              </Card>

              <div className="space-y-6">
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
                            <p className="text-xs text-muted-foreground">Budget: {projet.budget}</p>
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
                      Alertes
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {alerts.length > 0 ? (
                        alerts.map((alert, idx) => {
                          const dotColor = alert.severity === "high" ? "bg-danger" : "bg-warning";
                          return (
                            <div key={alert.text + idx} className="flex items-start gap-2 rounded-lg border border-border bg-surface-elevated p-3">
                              <div className={"mt-0.5 h-2 w-2 rounded-full " + dotColor}/>
                              <p className="text-sm">{alert.text}</p>
                            </div>
                          );
                        })
                      ) : (
                        <p className="text-sm text-muted-foreground">Aucune alerte</p>
                      )}
                    </div>
                  </CardContent>
                </Card>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
