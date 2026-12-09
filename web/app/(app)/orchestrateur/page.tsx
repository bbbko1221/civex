"use client";

import {useState, useEffect} from "react";
import {Card, CardContent, CardHeader, CardTitle, CardDescription} from "@/components/ui/card";
import {Badge} from "@/components/ui/badge";
import {Button} from "@/components/ui/button";
import {Toggle} from "@/components/ui/toggle";
import {useProject} from "@/components/providers/project-provider";
import {
  Bot, Play, Pause, RefreshCw, CheckCircle, XCircle, Clock, AlertTriangle,
  Zap, Activity, Terminal, ChevronDown, ChevronRight, Settings, Filter,
  Square, RotateCcw, Trash2, Download, Search, Cpu, Wifi, WifiOff
} from "lucide-react";

type AgentStatus = "running" | "idle" | "waiting" | "error" | "stopped";

type Agent = {
  id: string;
  name: string;
  description: string;
  status: AgentStatus;
  task: string;
  progress: number;
  mcp: string;
  lastRun: string;
  duration: string;
};

type LogEntry = {
  id: string;
  time: string;
  agent: string;
  type: "info" | "success" | "warning" | "error";
  message: string;
};

const initialAgents: Agent[] = [
  {id: "topographie", name: "Agent Topographie", description: "Extraction et traitement des données topographiques", status: "running", task: "Extraction points topo DWG", progress: 72, mcp: "AutoCAD / Civil 3D MCP", lastRun: "Il y a 2 min", duration: "~5 min"},
  {id: "trace", name: "Agent Tracé", description: "Génération et optimisation du tracé routier", status: "running", task: "Génération variante tracé", progress: 45, mcp: "Covadis MCP", lastRun: "Il y a 5 min", duration: "~15 min"},
  {id: "profil", name: "Agent Profil", description: "Calcul des profils en long et en travers", status: "waiting", task: "En attente de données", progress: 0, mcp: "AutoCAD / Civil 3D MCP", lastRun: "Il y a 1 h", duration: "~10 min"},
  {id: "cubatures", name: "Agent Cubatures", description: "Calcul des volumes et métrés", status: "idle", task: "Prêt", progress: 0, mcp: "Excel MCP", lastRun: "Il y a 3 h", duration: "~8 min"},
  {id: "rapport", name: "Agent Rapport", description: "Génération de documents et rapports", status: "idle", task: "Prêt", progress: 0, mcp: "Fichiers & OS MCP", lastRun: "Hier", duration: "~3 min"},
  {id: "conformite", name: "Agent Conformité", description: "Vérification de la conformité réglementaire", status: "stopped", task: "Arrêté manuellement", progress: 0, mcp: "Fichiers & OS MCP", lastRun: "Il y a 2 h", duration: "~12 min"},
];

const initialLogs: LogEntry[] = [
  {id: "l1", time: "09:42:15", agent: "Topographie", type: "success", message: "Extraction de 4 512 points topographiques terminée (LEV_TOPO.dwg)"},
  {id: "l2", time: "09:41:02", agent: "Tracé", type: "info", message: "Calcul de la variante 1 en cours — rayon minimal 250m respecté"},
  {id: "l3", time: "09:39:48", agent: "Topographie", type: "info", message: "Génération des courbes de niveau (intervalle 1m)"},
  {id: "l4", time: "09:35:22", agent: "Conformité", type: "warning", message: "Clause 12.3 du CCTP : délais de pénalités non spécifiés"},
  {id: "l5", time: "09:31:10", agent: "Tracé", type: "success", message: "Alignement optimal trouvé — 3 clothoïdes calculées"},
  {id: "l6", time: "09:28:44", agent: "Système", type: "info", message: "MCP AutoCAD reconnecté automatiquement"},
  {id: "l7", time: "09:25:33", agent: "Topographie", type: "info", message: "Importation des données topographiques (2 fichiers)"},
  {id: "l8", time: "09:20:01", agent: "Système", type: "success", message: "Session orchestrateur démarrée — 6 agents initialisés"},
  {id: "l9", time: "09:15:22", agent: "Conformité", type: "error", message: "Échec de l'analyse : document CCTP introuvable"},
  {id: "l10", time: "09:10:05", agent: "Rapport", type: "success", message: "Rapport d'études préliminaires généré (PDF, 24 pages)"},
];

const statusConfig: Record<AgentStatus, {label: string; color: string; bgColor: string; icon: typeof Play}> = {
  running: {label: "En cours", color: "text-success", bgColor: "bg-success/10", icon: Play},
  idle: {label: "Prêt", color: "text-primary", bgColor: "bg-primary/10", icon: CheckCircle},
  waiting: {label: "En attente", color: "text-warning", bgColor: "bg-warning/10", icon: Clock},
  error: {label: "Erreur", color: "text-danger", bgColor: "bg-danger/10", icon: XCircle},
  stopped: {label: "Arrêté", color: "text-muted-foreground", bgColor: "bg-muted/10", icon: Square},
};

const logTypeConfig: Record<LogEntry["type"], {color: string; dot: string}> = {
  info: {color: "text-primary", dot: "bg-primary"},
  success: {color: "text-success", dot: "bg-success"},
  warning: {color: "text-warning", dot: "bg-warning"},
  error: {color: "text-danger", dot: "bg-danger"},
};

export default function OrchestrateurPage() {
  const {currentProject} = useProject();
  const [agents, setAgents] = useState<Agent[]>(initialAgents);
  const [logs, setLogs] = useState<LogEntry[]>(initialLogs);
  const [filter, setFilter] = useState<"all" | AgentStatus>("all");
  const [logFilter, setLogFilter] = useState<"all" | LogEntry["type"]>("all");
  const [searchQuery, setSearchQuery] = useState("");
  const [expandedAgent, setExpandedAgent] = useState<string | null>(null);
  const [autoRefresh, setAutoRefresh] = useState(true);

  useEffect(() => {
    if (!autoRefresh) return;
    const interval = setInterval(() => {
      setAgents((prev) => prev.map((agent) => {
        if (agent.status === "running" && agent.progress < 100) {
          const increment = Math.floor(Math.random() * 5) + 1;
          const newProgress = Math.min(agent.progress + increment, 100);
          if (newProgress >= 100) {
            return {...agent, progress: 100, status: "idle" as AgentStatus, task: "Terminé", lastRun: "À l'instant"};
          }
          return {...agent, progress: newProgress};
        }
        return agent;
      }));
    }, 3000);
    return () => clearInterval(interval);
  }, [autoRefresh]);

  const toggleAgent = (agentId: string) => {
    setAgents((prev) => prev.map((agent) => {
      if (agent.id !== agentId) return agent;
      if (agent.status === "running" || agent.status === "waiting") {
        return {...agent, status: "stopped" as AgentStatus, task: "Arrêté manuellement"};
      }
      return {...agent, status: "running" as AgentStatus, task: "Relancé", progress: 0};
    }));
    const agent = agents.find((a) => a.id === agentId);
    if (agent) {
      const newLog: LogEntry = {
        id: `l${Date.now()}`,
        time: new Date().toLocaleTimeString("fr-FR", {hour: "2-digit", minute: "2-digit", second: "2-digit"}),
        agent: agent.name.replace("Agent ", ""),
        type: agent.status === "running" || agent.status === "waiting" ? "warning" : "success",
        message: agent.status === "running" || agent.status === "waiting" ? `Agent arrêté manuellement` : `Agent relancé`,
      };
      setLogs((prev) => [newLog, ...prev]);
    }
  };

  const stopAll = () => {
    setAgents((prev) => prev.map((agent) =>
      agent.status === "running" || agent.status === "waiting" ? {...agent, status: "stopped" as AgentStatus, task: "Arrêté manuellement"} : agent
    ));
  };

  const startAll = () => {
    setAgents((prev) => prev.map((agent) =>
      agent.status === "stopped" || agent.status === "error" ? {...agent, status: "running" as AgentStatus, task: "Relancé", progress: 0} : agent
    ));
  };

  const filteredAgents = agents.filter((agent) => {
    if (filter !== "all" && agent.status !== filter) return false;
    if (searchQuery && !agent.name.toLowerCase().includes(searchQuery.toLowerCase())) return false;
    return true;
  });

  const filteredLogs = logs.filter((log) => {
    if (logFilter !== "all" && log.type !== logFilter) return false;
    if (searchQuery && !log.message.toLowerCase().includes(searchQuery.toLowerCase()) && !log.agent.toLowerCase().includes(searchQuery.toLowerCase())) return false;
    return true;
  });

  const runningCount = agents.filter((a) => a.status === "running").length;
  const waitingCount = agents.filter((a) => a.status === "waiting").length;
  const errorCount = agents.filter((a) => a.status === "error").length;

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-lg font-semibold">Orchestrateur IA</h1>
            <p className="text-xs text-muted-foreground">
              {currentProject ? currentProject.metadata.nom : "Gestion des agents et journal d'exécution"}
            </p>
          </div>
          <div className="flex items-center gap-3">
            <Toggle
              enabled={autoRefresh}
              onChange={setAutoRefresh}
              label="Auto-refresh"
              size="sm"
            />
            <Button variant="outline" size="sm" className="h-8 gap-1" onClick={startAll}>
              <Play className="h-3.5 w-3.5"/> Tout démarrer
            </Button>
            <Button variant="outline" size="sm" className="h-8 gap-1" onClick={stopAll}>
              <Square className="h-3.5 w-3.5"/> Tout arrêter
            </Button>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-6 scrollbar-thin">
        <div className="space-y-6">
          {/* Stats */}
          <div className="grid grid-cols-4 gap-4">
            <div className="rounded-lg border border-border bg-surface p-4">
              <div className="flex items-center gap-2">
                <Activity className="h-4 w-4 text-success"/>
                <span className="text-xs text-muted-foreground">En cours</span>
              </div>
              <p className="mt-1 text-2xl font-bold text-success">{runningCount}</p>
            </div>
            <div className="rounded-lg border border-border bg-surface p-4">
              <div className="flex items-center gap-2">
                <Clock className="h-4 w-4 text-warning"/>
                <span className="text-xs text-muted-foreground">En attente</span>
              </div>
              <p className="mt-1 text-2xl font-bold text-warning">{waitingCount}</p>
            </div>
            <div className="rounded-lg border border-border bg-surface p-4">
              <div className="flex items-center gap-2">
                <XCircle className="h-4 w-4 text-danger"/>
                <span className="text-xs text-muted-foreground">Erreurs</span>
              </div>
              <p className="mt-1 text-2xl font-bold text-danger">{errorCount}</p>
            </div>
            <div className="rounded-lg border border-border bg-surface p-4">
              <div className="flex items-center gap-2">
                <Bot className="h-4 w-4 text-primary"/>
                <span className="text-xs text-muted-foreground">Total agents</span>
              </div>
              <p className="mt-1 text-2xl font-bold text-primary">{agents.length}</p>
            </div>
          </div>

          {/* Agents */}
          <Card className="border-border bg-surface">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle className="flex items-center gap-2"><Bot className="h-4 w-4"/> Agents IA</CardTitle>
                  <CardDescription>État et contrôle des agents d&apos;automatisation</CardDescription>
                </div>
                <div className="flex items-center gap-2">
                  <div className="relative">
                    <Search className="absolute left-2.5 top-2 h-3.5 w-3.5 text-muted-foreground"/>
                    <input
                      type="text"
                      placeholder="Rechercher..."
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      className="h-8 w-40 rounded-md border border-border bg-transparent pl-8 pr-3 text-xs placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
                    />
                  </div>
                  <div className="flex items-center gap-1 rounded-md border border-border p-0.5">
                    {(["all", "running", "waiting", "stopped", "error"] as const).map((f) => (
                      <button
                        key={f}
                        onClick={() => setFilter(f)}
                        className={"h-6 rounded px-2 text-[10px] font-medium transition-colors " + (filter === f ? "bg-border text-foreground" : "text-muted-foreground hover:text-foreground")}
                      >
                        {f === "all" ? "Tous" : statusConfig[f].label}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {filteredAgents.map((agent) => {
                  const config = statusConfig[agent.status];
                  const StatusIcon = config.icon;
                  const isExpanded = expandedAgent === agent.id;
                  return (
                    <div key={agent.id} className={"rounded-lg border bg-surface-elevated transition-colors " + (agent.status === "running" ? "border-success/30" : agent.status === "error" ? "border-danger/30" : "border-border")}>
                      <div className="flex items-center gap-3 p-3">
                        <div className={"flex h-9 w-9 items-center justify-center rounded-md " + config.bgColor}>
                          <StatusIcon className={"h-4 w-4 " + config.color}/>
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2">
                            <span className="text-sm font-medium">{agent.name}</span>
                            <Badge variant={agent.status === "running" ? "success" : agent.status === "waiting" ? "warning" : agent.status === "error" ? "danger" : "default"} className="text-[10px]">
                              {config.label}
                            </Badge>
                          </div>
                          <p className="text-xs text-muted-foreground truncate">{agent.task}</p>
                        </div>
                        {agent.status === "running" && (
                          <div className="w-24">
                            <div className="flex items-center justify-between text-[10px] text-muted-foreground mb-1">
                              <span>Progression</span>
                              <span>{agent.progress}%</span>
                            </div>
                            <div className="h-1.5 rounded-full bg-border overflow-hidden">
                              <div className="h-full rounded-full bg-success transition-all duration-500" style={{width: agent.progress + "%"}}/>
                            </div>
                          </div>
                        )}
                        <div className="text-right text-xs text-muted-foreground hidden lg:block">
                          <p>{agent.lastRun}</p>
                          <p className="text-[10px]">Durée: {agent.duration}</p>
                        </div>
                        <button
                          onClick={() => setExpandedAgent(isExpanded ? null : agent.id)}
                          className="text-muted-foreground hover:text-foreground"
                        >
                          {isExpanded ? <ChevronDown className="h-4 w-4"/> : <ChevronRight className="h-4 w-4"/>}
                        </button>
                        <button
                          onClick={() => toggleAgent(agent.id)}
                          className={"flex h-7 w-7 items-center justify-center rounded-md transition-colors " + (agent.status === "running" || agent.status === "waiting" ? "bg-danger/10 text-danger hover:bg-danger/20" : "bg-success/10 text-success hover:bg-success/20")}
                          title={agent.status === "running" || agent.status === "waiting" ? "Arrêter" : "Démarrer"}
                        >
                          {(agent.status === "running" || agent.status === "waiting") ? <Square className="h-3 w-3"/> : <Play className="h-3 w-3"/>}
                        </button>
                      </div>
                      {isExpanded && (
                        <div className="border-t border-border px-3 py-3 space-y-2">
                          <div className="grid grid-cols-3 gap-4 text-xs">
                            <div>
                              <span className="text-muted-foreground">Description</span>
                              <p className="mt-0.5 font-medium">{agent.description}</p>
                            </div>
                            <div>
                              <span className="text-muted-foreground">Connecteur MCP</span>
                              <p className="mt-0.5 font-medium">{agent.mcp}</p>
                            </div>
                            <div>
                              <span className="text-muted-foreground">Durée estimée</span>
                              <p className="mt-0.5 font-medium">{agent.duration}</p>
                            </div>
                          </div>
                          <div className="flex gap-2 pt-2">
                            <Button variant="ghost" size="sm" className="h-7 text-xs gap-1">
                              <Settings className="h-3 w-3"/> Configurer
                            </Button>
                            <Button variant="ghost" size="sm" className="h-7 text-xs gap-1">
                              <RotateCcw className="h-3 w-3"/> Relancer
                            </Button>
                            <Button variant="ghost" size="sm" className="h-7 text-xs gap-1">
                              <Download className="h-3 w-3"/> Exporter logs
                            </Button>
                          </div>
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </CardContent>
          </Card>

          {/* Logs */}
          <Card className="border-border bg-surface">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle className="flex items-center gap-2"><Terminal className="h-4 w-4"/> Journal d&apos;exécution</CardTitle>
                  <CardDescription>Historique des opérations des agents</CardDescription>
                </div>
                <div className="flex items-center gap-2">
                  <div className="flex items-center gap-1 rounded-md border border-border p-0.5">
                    {(["all", "info", "success", "warning", "error"] as const).map((f) => (
                      <button
                        key={f}
                        onClick={() => setLogFilter(f)}
                        className={"h-6 rounded px-2 text-[10px] font-medium transition-colors " + (logFilter === f ? "bg-border text-foreground" : "text-muted-foreground hover:text-foreground")}
                      >
                        {f === "all" ? "Tous" : f === "info" ? "Info" : f === "success" ? "Succès" : f === "warning" ? "Alertes" : "Erreurs"}
                      </button>
                    ))}
                  </div>
                  <Button variant="ghost" size="sm" className="h-7 text-xs gap-1" onClick={() => setLogs([])}>
                    <Trash2 className="h-3 w-3"/> Vider
                  </Button>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-1 max-h-80 overflow-y-auto scrollbar-thin">
                {filteredLogs.map((log) => {
                  const logConfig = logTypeConfig[log.type];
                  return (
                    <div key={log.id} className="flex items-start gap-3 rounded-md px-2 py-1.5 hover:bg-surface-elevated/50 transition-colors">
                      <span className={"mt-1.5 h-1.5 w-1.5 rounded-full shrink-0 " + logConfig.dot}/>
                      <span className="w-16 shrink-0 text-[10px] font-mono text-muted-foreground">{log.time}</span>
                      <span className={"w-20 shrink-0 text-[10px] font-medium " + logConfig.color}>{log.agent}</span>
                      <p className="flex-1 text-xs text-muted-foreground">{log.message}</p>
                    </div>
                  );
                })}
                {filteredLogs.length === 0 && (
                  <p className="py-4 text-center text-xs text-muted-foreground">Aucun log à afficher</p>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
