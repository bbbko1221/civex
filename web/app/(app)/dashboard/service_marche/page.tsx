"use client";

import {useState} from "react";
import {Card, CardContent, CardHeader, CardTitle, CardDescription} from "@/components/ui/card";
import {Badge} from "@/components/ui/badge";
import {Button} from "@/components/ui/button";
import {Input} from "@/components/ui/input";
import {roleLabels} from "@/lib/rbac";
import {useProject} from "@/components/providers/project-provider";
import {useMarket} from "@/lib/market-context";
import {useSettings} from "@/lib/settings-context";
import {useDatabase} from "@/lib/database-context";
import {
  FileText, Send, ClipboardCheck, AlertTriangle, Search, RefreshCw, Download,
  Star, Bookmark, ExternalLink, Calendar, Building, MapPin, TrendingUp,
  Filter, Eye, ChevronDown, ChevronRight, Wifi, WifiOff, Clock, CheckCircle,
  Globe, Layers, DollarSign, BarChart3, FileSpreadsheet, Archive
} from "lucide-react";

export default function ServiceMarcheDashboard() {
  const {currentProject} = useProject();
  const {settings} = useSettings();
  const {isConnected: dbConnected, lastSync: dbLastSync} = useDatabase();
  const {
    stats, isConnected: marketConnected, lastSync: marketLastSync, isLoading,
    searchQuery, setSearchQuery, filterType, setFilterType,
    filterStatut, setFilterStatut, toggleFavori, marquerRetenu,
    sync, filteredNotices, notices,
  } = useMarket();

  const [viewMode, setViewMode] = useState<"2d" | "3d" | "cesium" | "split">(settings.mapDefaultView);
  const [expandedNotice, setExpandedNotice] = useState<string | null>(null);
  const [showFilters, setShowFilters] = useState(false);

  const viewModes = [
    {id: "2d", label: "2D"},
    {id: "3d", label: "3D"},
    {id: "cesium", label: "Cesium"},
    {id: "split", label: "Split"},
  ];

  const statutColors: Record<string, string> = {
    "Ouvert": "success",
    "Clôturé": "default",
    "En cours d'évaluation": "warning",
    "Attribué": "cyan",
    "Annulé": "danger",
  };

  const typeColors: Record<string, string> = {
    "Appel d'offres": "primary",
    "Avis de préqualification": "purple",
    "Avis de manifestation": "warning",
    "Marché gré-à-gré": "cyan",
  };

  const statsCards = [
    {title: "Total avis", value: stats.totalNotices, icon: FileText, color: "text-primary"},
    {title: "Ouverts", value: stats.ouvertes, icon: Globe, color: "text-success"},
    {title: "Clôturés", value: stats.cloturees, icon: Archive, color: "text-muted-foreground"},
    {title: "Attribués", value: stats.attribuees, icon: CheckCircle, color: "text-cyan"},
  ];

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-lg font-semibold">Service Marché</h1>
            <p className="text-xs text-muted-foreground">
              {currentProject ? currentProject.metadata.nom : "Marchés publics et appels d'offres"}
            </p>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-1.5 rounded-md border border-border bg-surface-elevated px-2.5 py-1" title={"Base de données — Dernière sync: " + dbLastSync}>
              <div className={"h-2 w-2 rounded-full " + (dbConnected ? "bg-success animate-pulse" : "bg-danger")}/>
              <span className={"text-xs " + (dbConnected ? "text-success" : "text-danger")}>DB</span>
            </div>
            <div className="flex items-center gap-1.5 rounded-md border border-border bg-surface-elevated px-2.5 py-1" title={"Portail des marchés — Dernière sync: " + marketLastSync}>
              <div className={"h-2 w-2 rounded-full " + (marketConnected ? "bg-success animate-pulse" : "bg-danger")}/>
              <span className={"text-xs " + (marketConnected ? "text-success" : "text-danger")}>AMP</span>
            </div>
            <Badge variant="cyan">{roleLabels.service_marche}</Badge>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-6 scrollbar-thin">
        <div className="space-y-6">
          {/* Stats */}
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
            {statsCards.map((stat) => {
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

          {/* Market Connection & Search */}
          <Card className="border-border bg-surface">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle className="flex items-center gap-2"><Globe className="h-4 w-4"/> Portail des Marchés Publics</CardTitle>
                  <CardDescription>Connexion au portail national des marchés publics — Dernière synchronisation : {marketLastSync}</CardDescription>
                </div>
                <Button variant="outline" size="sm" className="h-8 gap-1" onClick={sync} disabled={isLoading}>
                  {isLoading ? <RefreshCw className="h-3.5 w-3.5 animate-spin"/> : <RefreshCw className="h-3.5 w-3.5"/>}
                  {isLoading ? "Synchronisation..." : "Synchroniser"}
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              <div className="flex items-center gap-3">
                <div className="relative flex-1">
                  <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground"/>
                  <input
                    type="text"
                    placeholder="Rechercher par référence, titre, organisme..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="h-9 w-full rounded-md border border-border bg-transparent pl-9 pr-3 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
                  />
                </div>
                <Button variant="outline" size="sm" className="h-9 gap-1" onClick={() => setShowFilters(!showFilters)}>
                  <Filter className="h-3.5 w-3.5"/> Filtres
                </Button>
              </div>
              {showFilters && (
                <div className="mt-3 flex items-center gap-3 rounded-md border border-border bg-surface-elevated p-3">
                  <div className="flex-1">
                    <label className="text-xs text-muted-foreground">Type</label>
                    <select
                      value={filterType}
                      onChange={(e) => setFilterType(e.target.value)}
                      className="mt-1 h-8 w-full rounded-md border border-border bg-surface px-3 text-xs"
                    >
                      <option value="all">Tous les types</option>
                      <option value="Appel d&apos;offres">Appel d&apos;offres</option>
                      <option value="Avis de préqualification">Avis de préqualification</option>
                      <option value="Avis de manifestation">Avis de manifestation</option>
                      <option value="Marché gré-à-gré">Marché gré-à-gré</option>
                    </select>
                  </div>
                  <div className="flex-1">
                    <label className="text-xs text-muted-foreground">Statut</label>
                    <select
                      value={filterStatut}
                      onChange={(e) => setFilterStatut(e.target.value)}
                      className="mt-1 h-8 w-full rounded-md border border-border bg-surface px-3 text-xs"
                    >
                      <option value="all">Tous les statuts</option>
                      <option value="Ouvert">Ouvert</option>
                      <option value="En cours d&apos;évaluation">En cours d&apos;évaluation</option>
                      <option value="Clôturé">Clôturé</option>
                      <option value="Attribué">Attribué</option>
                      <option value="Annulé">Annulé</option>
                    </select>
                  </div>
                  <div className="pt-4">
                    <Button variant="ghost" size="sm" className="h-8 text-xs" onClick={() => {setFilterType("all"); setFilterStatut("all"); setSearchQuery("");}}>
                      Réinitialiser
                    </Button>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>

          {/* Notices List */}
          <Card className="border-border bg-surface">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle className="flex items-center gap-2"><FileText className="h-4 w-4"/> Avis de marchés</CardTitle>
                  <CardDescription>{filteredNotices.length} avis trouvé(s) · Montant total : {(stats.montantTotal / 1000000).toFixed(1)}M MAD</CardDescription>
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant="success">{stats.ouvertes} ouverts</Badge>
                  <Badge variant="cyan">{notices.filter((n) => n.estRetenu).length} retenus</Badge>
                  <Badge variant="purple">{notices.filter((n) => n.estFavori).length} favoris</Badge>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {filteredNotices.map((notice) => {
                  const isExpanded = expandedNotice === notice.id;
                  return (
                    <div key={notice.id} className={"rounded-lg border bg-surface-elevated transition-colors " + (notice.estRetenu ? "border-cyan/40" : "border-border")}>
                      <div className="flex items-center gap-3 p-3">
                        <div className="flex h-9 w-9 items-center justify-center rounded-md bg-primary/10">
                          <FileText className="h-4 w-4 text-primary"/>
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2">
                            <span className="text-sm font-medium truncate">{notice.title}</span>
                            {notice.estFavori && <Star className="h-3 w-3 text-warning fill-warning shrink-0"/>}
                            {notice.estRetenu && <Bookmark className="h-3 w-3 text-cyan fill-cyan shrink-0"/>}
                          </div>
                          <div className="flex items-center gap-2 mt-0.5">
                            <span className="text-xs text-muted-foreground">{notice.reference}</span>
                            <span className="text-xs text-muted-foreground">·</span>
                            <span className="text-xs text-muted-foreground">{notice.organisme}</span>
                          </div>
                        </div>
                        <Badge variant={typeColors[notice.type] as "default" | "success" | "warning" | "danger" | "purple" | "cyan"} className="text-[10px] shrink-0">{notice.type}</Badge>
                        <Badge variant={statutColors[notice.statut] as "default" | "success" | "warning" | "danger" | "purple" | "cyan"} className="text-[10px] shrink-0">{notice.statut}</Badge>
                        <div className="text-right shrink-0">
                          <p className="text-xs font-medium">{(notice.montantEstime / 1000000).toFixed(1)}M MAD</p>
                          <p className="text-[10px] text-muted-foreground">Limite: {notice.dateLimite}</p>
                        </div>
                        <button onClick={() => setExpandedNotice(isExpanded ? null : notice.id)} className="text-muted-foreground hover:text-foreground shrink-0">
                          {isExpanded ? <ChevronDown className="h-4 w-4"/> : <ChevronRight className="h-4 w-4"/>}
                        </button>
                      </div>
                      {isExpanded && (
                        <div className="border-t border-border px-3 py-3">
                          <div className="grid grid-cols-3 gap-4 text-xs">
                            <div>
                              <span className="text-muted-foreground">Description</span>
                              <p className="mt-0.5 font-medium">{notice.description}</p>
                            </div>
                            <div>
                              <span className="text-muted-foreground">Lieu</span>
                              <p className="mt-0.5 font-medium">{notice.lieu}</p>
                              <span className="text-muted-foreground mt-2 block">Secteur</span>
                              <p className="mt-0.5 font-medium">{notice.secteur}</p>
                            </div>
                            <div>
                              <span className="text-muted-foreground">Publication</span>
                              <p className="mt-0.5 font-medium">{notice.datePublication}</p>
                              <span className="text-muted-foreground mt-2 block">Date limite</span>
                              <p className="mt-0.5 font-medium">{notice.dateLimite}</p>
                            </div>
                          </div>
                          {notice.documents.length > 0 && (
                            <div className="mt-3 pt-3 border-t border-border/50">
                              <p className="text-xs font-medium mb-2">Documents ({notice.documents.length})</p>
                              <div className="flex flex-wrap gap-2">
                                {notice.documents.map((doc, idx) => (
                                  <div key={idx} className="flex items-center gap-2 rounded-md border border-border bg-surface px-2.5 py-1.5">
                                    <FileSpreadsheet className="h-3 w-3 text-primary"/>
                                    <span className="text-xs">{doc.nom}</span>
                                    <span className="text-[10px] text-muted-foreground">{doc.taille}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}
                          <div className="mt-3 pt-3 border-t border-border/50 flex items-center gap-2">
                            <Button variant="ghost" size="sm" className="h-7 text-xs gap-1" onClick={() => toggleFavori(notice.id)}>
                              <Star className={"h-3 w-3 " + (notice.estFavori ? "text-warning fill-warning" : "")}/>
                              {notice.estFavori ? "Retirer favori" : "Ajouter favori"}
                            </Button>
                            <Button variant="ghost" size="sm" className="h-7 text-xs gap-1" onClick={() => marquerRetenu(notice.id)}>
                              <Bookmark className={"h-3 w-3 " + (notice.estRetenu ? "text-cyan fill-cyan" : "")}/>
                              {notice.estRetenu ? "Retirer retenu" : "Marquer retenu"}
                            </Button>
                            <Button variant="ghost" size="sm" className="h-7 text-xs gap-1">
                              <ExternalLink className="h-3 w-3"/> Voir sur le portail
                            </Button>
                            <Button variant="ghost" size="sm" className="h-7 text-xs gap-1">
                              <Download className="h-3 w-3"/> Télécharger DCE
                            </Button>
                          </div>
                        </div>
                      )}
                    </div>
                  );
                })}
                {filteredNotices.length === 0 && (
                  <div className="py-8 text-center text-sm text-muted-foreground">
                    Aucun avis trouvé avec ces critères
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Charts Row */}
          <div className="grid gap-6 lg:grid-cols-2">
            <Card className="border-border bg-surface">
              <CardHeader>
                <CardTitle className="flex items-center gap-2"><BarChart3 className="h-4 w-4 text-primary"/> Répartition par secteur</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {stats.parSecteur.map((item) => (
                    <div key={item.secteur} className="flex items-center gap-3">
                      <div className="flex-1">
                        <div className="flex items-center justify-between text-xs mb-1">
                          <span className="font-medium">{item.secteur}</span>
                          <span className="text-muted-foreground">{item.count} avis · {(item.montant / 1000000).toFixed(1)}M MAD</span>
                        </div>
                        <div className="h-2 rounded-full bg-border overflow-hidden">
                          <div className="h-full rounded-full bg-primary/60 transition-all" style={{width: (item.count / stats.totalNotices * 100) + "%"}}/>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card className="border-border bg-surface">
              <CardHeader>
                <CardTitle className="flex items-center gap-2"><TrendingUp className="h-4 w-4 text-success"/> Répartition par type</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {stats.parType.map((item) => (
                    <div key={item.type} className="flex items-center justify-between rounded-md border border-border bg-surface-elevated p-3">
                      <div className="flex items-center gap-2">
                        <div className="h-2 w-2 rounded-full bg-primary"/>
                        <span className="text-sm font-medium">{item.type}</span>
                      </div>
                      <div className="flex items-center gap-3">
                        <span className="text-xs text-muted-foreground">{item.count} avis</span>
                        <Badge variant="default" className="text-[10px]">{Math.round(item.count / stats.totalNotices * 100)}%</Badge>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Map */}
          <Card className="border-border bg-surface min-w-0">
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle>Carte & Vue terrain</CardTitle>
              <span className="text-xs text-muted-foreground">Mode : SIG & Altimétrie</span>
            </CardHeader>
            <CardContent className="p-0">
              <div className="relative h-[280px] overflow-hidden">
                <div className="flex h-full w-full items-center justify-center bg-background text-sm text-muted-foreground">
                  <div className="text-center">
                    <Layers className="mx-auto h-8 w-8 text-muted-foreground/50"/>
                    <p className="mt-2">Carte interactive — {viewMode.toUpperCase()}</p>
                    <p className="text-xs text-muted-foreground/70">Intégration Cesium/Leaflet en cours</p>
                  </div>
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
      </div>
    </div>
  );
}
