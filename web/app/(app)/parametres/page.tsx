"use client";

import {useState} from "react";
import {useRouter} from "next/navigation";
import {Card, CardContent, CardHeader, CardTitle, CardDescription} from "@/components/ui/card";
import {Button} from "@/components/ui/button";
import {Badge} from "@/components/ui/badge";
import {Input} from "@/components/ui/input";
import {Label} from "@/components/ui/label";
import {Toggle} from "@/components/ui/toggle";
import {useAuth} from "@/lib/auth-context";
import {useProject} from "@/components/providers/project-provider";
import {useSettings} from "@/lib/settings-context";
import {roleLabels} from "@/lib/rbac";
import {
  Settings, Shield, Cpu, Database, Globe, Palette, Zap, Users, HardDrive,
  Wifi, RefreshCw, Download, Save, RotateCcw, ChevronRight,
  Monitor, Layers, Clock, CheckCircle, Server, Upload
} from "lucide-react";

type SettingsSection = "general" | "workflow" | "ai" | "connectors" | "data" | "users" | "display" | "api";

const sections: {id: SettingsSection; label: string; icon: typeof Settings; description: string}[] = [
  {id: "general", label: "Général", icon: Settings, description: "Paramètres généraux de l'application"},
  {id: "workflow", label: "Flux de travail", icon: Layers, description: "Configuration des étapes et validations"},
  {id: "ai", label: "Intelligence Artificielle", icon: Cpu, description: "Modèles IA et seuils de confiance"},
  {id: "connectors", label: "Connecteurs MCP", icon: Wifi, description: "Gestion des connecteurs externes"},
  {id: "data", label: "Données & Stockage", icon: Database, description: "Sauvegarde et rétention des données"},
  {id: "users", label: "Utilisateurs & Rôles", icon: Users, description: "Gestion des accès et permissions"},
  {id: "display", label: "Affichage", icon: Monitor, description: "Thème, carte et unités"},
  {id: "api", label: "API & Intégrations", icon: Server, description: "Clés API et endpoints"},
];

const mcpConnectors = [
  {id: "autocad", name: "AutoCAD / Civil 3D MCP", description: "Conception et dessin assisté", icon: "A", color: "#EF4444"},
  {id: "covadis", name: "Covadis MCP", description: "Calculs topographiques et VRD", icon: "C", color: "#10B981"},
  {id: "revit", name: "Revit MCP", description: "Modélisation BIM et architecture", icon: "R", color: "#2563EB"},
  {id: "excel", name: "Excel MCP", description: "Tableurs et calculs financiers", icon: "X", color: "#16A34A"},
  {id: "openclaw", name: "OpenClaw MCP", description: "Assistant IA et orchestration", icon: "O", color: "#7C3AED"},
  {id: "files", name: "Fichiers & OS MCP", description: "Gestion de fichiers et système", icon: "D", color: "#64748B"},
];

const rolesList = [
  {id: "ceo", name: "CEO / Directeur", permissions: "Accès complet", users: 1, color: "purple"},
  {id: "cdp", name: "Chef de Projet", permissions: "Pilotage et validation", users: 2, color: "default"},
  {id: "ingenieur", name: "Ingénieur d'Études", permissions: "Calculs et conception", users: 3, color: "success"},
  {id: "technicien", name: "Technicien / Projeteur", permissions: "Données et imports", users: 4, color: "warning"},
  {id: "service_marche", name: "Service Marché", permissions: "Marchés et contrats", users: 2, color: "cyan"},
];

export default function ParametresPage() {
  const {logout, user} = useAuth();
  const {currentProject, projects} = useProject();
  const {settings, updateSetting, resetSettings} = useSettings();
  const router = useRouter();
  const [activeSection, setActiveSection] = useState<SettingsSection>("general");
  const [saved, setSaved] = useState(false);

  const handleSave = () => {
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const handleReset = () => {
    resetSettings();
  };

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  const renderGeneral = () => (
    <div className="space-y-6">
      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Globe className="h-4 w-4"/> Langue & Notifications</CardTitle>
          <CardDescription>Préférences de communication et langue de l&apos;interface</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <Label>Langue de l&apos;interface</Label>
              <p className="text-xs text-muted-foreground mt-0.5">Sélectionnez la langue</p>
            </div>
            <select
              value={settings.language}
              onChange={(e) => updateSetting("language", e.target.value as typeof settings.language)}
              className="h-8 rounded-md border border-border bg-surface-elevated px-3 text-sm"
            >
              <option value="fr">Français</option>
              <option value="ar">العربية</option>
              <option value="en">English</option>
            </select>
          </div>
          <div className="border-t border-border pt-4">
            <Toggle
              enabled={settings.notifications}
              onChange={(v) => updateSetting("notifications", v)}
              label="Notifications push"
              description="Recevoir des alertes en temps réel"
            />
          </div>
          <div>
            <Toggle
              enabled={settings.emailNotifications}
              onChange={(v) => updateSetting("emailNotifications", v)}
              label="Notifications par email"
              description="Résumé quotidien par email"
            />
          </div>
          <div>
            <Toggle
              enabled={settings.soundNotifications}
              onChange={(v) => updateSetting("soundNotifications", v)}
              label="Sons de notification"
              description="Alerte sonore pour les événements importants"
            />
          </div>
        </CardContent>
      </Card>

      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Save className="h-4 w-4"/> Sauvegarde automatique</CardTitle>
          <CardDescription>Enregistrement automatique des modifications</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <Toggle
            enabled={settings.autoSave}
            onChange={(v) => updateSetting("autoSave", v)}
            label="Sauvegarde automatique"
            description="Enregistrer les modifications automatiquement"
          />
          {settings.autoSave && (
            <div className="ml-14">
              <Label className="text-xs">Intervalle (minutes)</Label>
              <Input
                type="number"
                min={1}
                max={30}
                value={settings.autoSaveInterval}
                onChange={(e) => updateSetting("autoSaveInterval", parseInt(e.target.value) || 5)}
                className="mt-1 h-8 w-24"
              />
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );

  const renderWorkflow = () => (
    <div className="space-y-6">
      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Layers className="h-4 w-4"/> Validation & Exécution</CardTitle>
          <CardDescription>Configuration du comportement du flux de travail</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <Toggle
            enabled={settings.autoValidation}
            onChange={(v) => updateSetting("autoValidation", v)}
            label="Validation automatique"
            description="Valider automatiquement les étapes quand tous les documents sont conformes"
          />
          <div className="border-t border-border pt-4">
            <Toggle
              enabled={settings.stepDependencies}
              onChange={(v) => updateSetting("stepDependencies", v)}
              label="Dépendances entre étapes"
              description="Impossible de passer à l&apos;étape suivante sans valider la précédente"
            />
          </div>
          <div className="border-t border-border pt-4">
            <Toggle
              enabled={settings.parallelExecution}
              onChange={(v) => updateSetting("parallelExecution", v)}
              label="Exécution parallèle"
              description="Permettre le traitement simultané de plusieurs étapes"
            />
          </div>
          <div className="border-t border-border pt-4">
            <Toggle
              enabled={settings.requireAllDocs}
              onChange={(v) => updateSetting("requireAllDocs", v)}
              label="Documents obligatoires"
              description="Exiger tous les documents requis avant validation"
            />
          </div>
          <div className="border-t border-border pt-4">
            <Toggle
              enabled={settings.notifyOnComplete}
              onChange={(v) => updateSetting("notifyOnComplete", v)}
              label="Notification de complétion"
              description="Notifier quand une étape est terminée"
            />
          </div>
          <div className="border-t border-border pt-4">
            <Toggle
              enabled={settings.strictMode}
              onChange={(v) => updateSetting("strictMode", v)}
              label="Mode strict"
              description="Bloquer toute progression en cas de conflit détecté"
            />
          </div>
        </CardContent>
      </Card>
    </div>
  );

  const renderAI = () => (
    <div className="space-y-6">
      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Cpu className="h-4 w-4"/> Modèle IA</CardTitle>
          <CardDescription>Configuration du moteur d&apos;intelligence artificielle</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <Toggle
            enabled={settings.aiEnabled}
            onChange={(v) => updateSetting("aiEnabled", v)}
            label="Activer l&apos;IA"
            description="Activer les fonctionnalités d&apos;intelligence artificielle"
          />
          {settings.aiEnabled && (
            <>
              <div className="border-t border-border pt-4">
                <Label className="text-xs">Modèle</Label>
                <select
                  value={settings.aiModel}
                  onChange={(e) => updateSetting("aiModel", e.target.value)}
                  className="mt-1 h-8 w-full rounded-md border border-border bg-surface-elevated px-3 text-sm"
                >
                  <option value="gpt-4">GPT-4 (Recommandé)</option>
                  <option value="gpt-3.5">GPT-3.5 Turbo</option>
                  <option value="claude">Claude 3.5 Sonnet</option>
                  <option value="llama">Llama 3.1 70B</option>
                  <option value="mistral">Mistral Large</option>
                </select>
              </div>
              <div className="border-t border-border pt-4">
                <Label className="text-xs">Seuil de confiance : {settings.confidenceThreshold}%</Label>
                <input
                  type="range"
                  min={50}
                  max={100}
                  value={settings.confidenceThreshold}
                  onChange={(e) => updateSetting("confidenceThreshold", parseInt(e.target.value))}
                  className="mt-2 w-full accent-primary"
                />
                <div className="flex justify-between text-[10px] text-muted-foreground mt-1">
                  <span>50% (Permissif)</span>
                  <span>100% (Strict)</span>
                </div>
              </div>
              <div className="border-t border-border pt-4">
                <Label className="text-xs">Température : {settings.temperature}</Label>
                <input
                  type="range"
                  min={0}
                  max={100}
                  value={settings.temperature * 100}
                  onChange={(e) => updateSetting("temperature", parseInt(e.target.value) / 100)}
                  className="mt-2 w-full accent-primary"
                />
                <div className="flex justify-between text-[10px] text-muted-foreground mt-1">
                  <span>0 (Déterministe)</span>
                  <span>1 (Créatif)</span>
                </div>
              </div>
            </>
          )}
        </CardContent>
      </Card>

      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Zap className="h-4 w-4"/> Capacités IA</CardTitle>
          <CardDescription>Activer/désactiver les fonctionnalités spécifiques</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <Toggle
            enabled={settings.enableVision}
            onChange={(v) => updateSetting("enableVision", v)}
            label="Vision par ordinateur"
            description="Analyse d&apos;images et plans numérisés"
          />
          <div className="border-t border-border pt-4">
            <Toggle
              enabled={settings.enableOcr}
              onChange={(v) => updateSetting("enableOcr", v)}
              label="OCR (Reconnaissance de texte)"
              description="Extraction de texte depuis les documents scannés"
            />
          </div>
          <div className="border-t border-border pt-4">
            <Toggle
              enabled={settings.autoAnalyze}
              onChange={(v) => updateSetting("autoAnalyze", v)}
              label="Analyse automatique"
              description="Analyser automatiquement les documents importés"
            />
          </div>
        </CardContent>
      </Card>
    </div>
  );

  const renderConnectors = () => (
    <div className="space-y-6">
      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Wifi className="h-4 w-4"/> Connecteurs MCP</CardTitle>
          <CardDescription>Gérer les connexions aux outils externes</CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {mcpConnectors.map((connector) => (
            <div key={connector.id} className="flex items-center justify-between rounded-lg border border-border bg-surface-elevated p-3">
              <div className="flex items-center gap-3">
                <div
                  className="flex h-9 w-9 items-center justify-center rounded-md border text-xs font-bold"
                  style={{color: connector.color, borderColor: connector.color + "44"}}
                >
                  {connector.icon}
                </div>
                <div>
                  <p className="text-sm font-medium">{connector.name}</p>
                  <p className="text-xs text-muted-foreground">{connector.description}</p>
                </div>
              </div>
              <Toggle
                enabled={settings[connector.id as keyof typeof settings] as boolean}
                onChange={(v) => updateSetting(connector.id as keyof typeof settings, v as never)}
                size="sm"
              />
            </div>
          ))}
        </CardContent>
      </Card>

      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><RefreshCw className="h-4 w-4"/> Reconnexion automatique</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <Toggle
            enabled={settings.autoReconnect}
            onChange={(v) => updateSetting("autoReconnect", v)}
            label="Reconnexion auto"
            description="Tenter de se reconnecter automatiquement en cas de déconnexion"
          />
          <div>
            <Label className="text-xs">Timeout de connexion (secondes)</Label>
            <Input
              type="number"
              min={5}
              max={120}
              value={settings.timeout}
              onChange={(e) => updateSetting("timeout", parseInt(e.target.value) || 30)}
              className="mt-1 h-8 w-24"
            />
          </div>
        </CardContent>
      </Card>
    </div>
  );

  const renderData = () => (
    <div className="space-y-6">
      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Database className="h-4 w-4"/> Sauvegarde</CardTitle>
          <CardDescription>Configuration des sauvegardes automatiques</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <Toggle
            enabled={settings.autoBackup}
            onChange={(v) => updateSetting("autoBackup", v)}
            label="Sauvegarde automatique"
            description="Sauvegarder les données automatiquement"
          />
          {settings.autoBackup && (
            <>
              <div className="border-t border-border pt-4">
                <Label className="text-xs">Intervalle de sauvegarde (heures)</Label>
                <Input
                  type="number"
                  min={1}
                  max={168}
                  value={settings.backupInterval}
                  onChange={(e) => updateSetting("backupInterval", parseInt(e.target.value) || 24)}
                  className="mt-1 h-8 w-24"
                />
              </div>
              <div className="border-t border-border pt-4">
                <Toggle
                  enabled={settings.compressBackups}
                  onChange={(v) => updateSetting("compressBackups", v)}
                  label="Compresser les sauvegardes"
                  description="Réduire la taille des fichiers de sauvegarde"
                />
              </div>
            </>
          )}
        </CardContent>
      </Card>

      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Clock className="h-4 w-4"/> Rétention & Export</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <Label className="text-xs">Durée de rétention (jours)</Label>
            <Input
              type="number"
              min={7}
              max={365}
              value={settings.retentionDays}
              onChange={(e) => updateSetting("retentionDays", parseInt(e.target.value) || 90)}
              className="mt-1 h-8 w-24"
            />
            <p className="text-[10px] text-muted-foreground mt-1">Les données plus anciennes seront supprimées automatiquement</p>
          </div>
          <div className="border-t border-border pt-4">
            <Label className="text-xs">Format d&apos;export par défaut</Label>
            <select
              value={settings.exportFormat}
              onChange={(e) => updateSetting("exportFormat", e.target.value)}
              className="mt-1 h-8 w-full rounded-md border border-border bg-surface-elevated px-3 text-sm"
            >
              <option value="json">JSON</option>
              <option value="csv">CSV</option>
              <option value="xlsx">Excel (XLSX)</option>
              <option value="pdf">PDF</option>
            </select>
          </div>
        </CardContent>
      </Card>

      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><HardDrive className="h-4 w-4"/> Stockage</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium">Projets actifs</p>
              <p className="text-xs text-muted-foreground">{projects.length} projet(s) chargé(s)</p>
            </div>
            <Badge variant="cyan">{currentProject ? currentProject.metadata.nom.substring(0, 20) : "Aucun"}</Badge>
          </div>
        </CardContent>
      </Card>
    </div>
  );

  const renderUsers = () => (
    <div className="space-y-6">
      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Shield className="h-4 w-4"/> Rôles & Permissions</CardTitle>
          <CardDescription>Gestion des accès par rôle utilisateur</CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {rolesList.map((role) => (
            <div key={role.id} className="flex items-center justify-between rounded-lg border border-border bg-surface-elevated p-3">
              <div className="flex items-center gap-3">
                <div className="flex h-9 w-9 items-center justify-center rounded-full bg-primary/10 text-xs font-bold text-primary">
                  {role.name.charAt(0)}
                </div>
                <div>
                  <p className="text-sm font-medium">{role.name}</p>
                  <p className="text-xs text-muted-foreground">{role.permissions}</p>
                </div>
              </div>
              <Badge variant={role.color as "default" | "success" | "warning" | "purple" | "cyan"}>{role.users} user(s)</Badge>
            </div>
          ))}
        </CardContent>
      </Card>

      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Users className="h-4 w-4"/> Session actuelle</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <div className="flex items-center gap-3 rounded-lg border border-border bg-surface-elevated p-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10 text-sm font-bold text-primary">
              {user?.avatar ?? "U"}
            </div>
            <div className="flex-1">
              <p className="text-sm font-medium">{user?.name ?? "Utilisateur"}</p>
              <p className="text-xs text-muted-foreground">{user?.email}</p>
            </div>
            <Badge variant={user?.role ? (user.role === "ceo" ? "purple" : user.role === "ingenieur" ? "success" : user.role === "technicien" ? "warning" : user.role === "service_marche" ? "cyan" : "default") : "default"}>
              {user?.role ? roleLabels[user.role] : "N/A"}
            </Badge>
          </div>
          <Button variant="outline" className="w-full" onClick={handleLogout}>
            Se déconnecter
          </Button>
        </CardContent>
      </Card>
    </div>
  );

  const renderDisplay = () => (
    <div className="space-y-6">
      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Palette className="h-4 w-4"/> Apparence</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <Label className="text-xs">Thème</Label>
            <div className="mt-2 flex gap-2">
              {(["dark", "light", "system"] as const).map((theme) => (
                <button
                  key={theme}
                  onClick={() => updateSetting("theme", theme)}
                  className={"flex-1 rounded-md border px-3 py-2 text-xs font-medium transition-colors " + (settings.theme === theme ? "border-primary bg-primary/10 text-primary" : "border-border bg-surface-elevated text-muted-foreground hover:text-foreground")}
                >
                  {theme === "dark" ? "Sombre" : theme === "light" ? "Clair" : "Système"}
                </button>
              ))}
            </div>
          </div>
          <div className="border-t border-border pt-4">
            <Label className="text-xs">Vue carte par défaut</Label>
            <div className="mt-2 flex gap-2">
              {[
                {id: "2d", label: "2D"},
                {id: "3d", label: "3D"},
                {id: "cesium", label: "Cesium"},
                {id: "split", label: "Split"},
              ].map((view) => (
                <button
                  key={view.id}
                  onClick={() => updateSetting("mapDefaultView", view.id as typeof settings.mapDefaultView)}
                  className={"flex-1 rounded-md border px-3 py-2 text-xs font-medium transition-colors " + (settings.mapDefaultView === view.id ? "border-primary bg-primary/10 text-primary" : "border-border bg-surface-elevated text-muted-foreground hover:text-foreground")}
                >
                  {view.label}
                </button>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>

      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Monitor className="h-4 w-4"/> Carte & Unités</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <Toggle
            enabled={settings.showGridLines}
            onChange={(v) => updateSetting("showGridLines", v)}
            label="Afficher la grille"
            description="Afficher les lignes de grille sur la carte"
          />
          <div className="border-t border-border pt-4">
            <Toggle
              enabled={settings.showCoordinates}
              onChange={(v) => updateSetting("showCoordinates", v)}
              label="Afficher les coordonnées"
              description="Montrer les coordonnées du curseur"
            />
          </div>
          <div className="border-t border-border pt-4">
            <Label className="text-xs">Unités de distance</Label>
            <div className="mt-2 flex gap-2">
              {[{id: "m", label: "Mètres"}, {id: "km", label: "Kilomètres"}, {id: "ft", label: "Pieds"}].map((unit) => (
                <button
                  key={unit.id}
                  onClick={() => updateSetting("distanceUnit", unit.id as typeof settings.distanceUnit)}
                  className={"flex-1 rounded-md border px-3 py-2 text-xs font-medium transition-colors " + (settings.distanceUnit === unit.id ? "border-primary bg-primary/10 text-primary" : "border-border bg-surface-elevated text-muted-foreground hover:text-foreground")}
                >
                  {unit.label}
                </button>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );

  const renderAPI = () => (
    <div className="space-y-6">
      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Server className="h-4 w-4"/> Limites & Sécurité</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <Toggle
            enabled={settings.rateLimitEnabled}
            onChange={(v) => updateSetting("rateLimitEnabled", v)}
            label="Limite de requêtes"
            description="Limiter le nombre de requêtes API par heure"
          />
          {settings.rateLimitEnabled && (
            <div className="ml-14">
              <Label className="text-xs">Requêtes/heure</Label>
              <Input
                type="number"
                min={100}
                max={10000}
                value={settings.rateLimit}
                onChange={(e) => updateSetting("rateLimit", parseInt(e.target.value) || 1000)}
                className="mt-1 h-8 w-32"
              />
            </div>
          )}
          <div className="border-t border-border pt-4">
            <Toggle
              enabled={settings.webhookEnabled}
              onChange={(v) => updateSetting("webhookEnabled", v)}
              label="Webhooks"
              description="Activer les notifications webhook sortantes"
            />
          </div>
          <div className="border-t border-border pt-4">
            <Toggle
              enabled={settings.loggingEnabled}
              onChange={(v) => updateSetting("loggingEnabled", v)}
              label="Journalisation"
              description="Enregistrer toutes les requêtes API"
            />
          </div>
        </CardContent>
      </Card>

      <Card className="border-border bg-surface">
        <CardHeader>
          <CardTitle className="flex items-center gap-2"><Download className="h-4 w-4"/> Export & Import</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          <Button variant="outline" className="w-full gap-2">
            <Download className="h-4 w-4"/> Exporter les paramètres
          </Button>
          <Button variant="outline" className="w-full gap-2">
            <Upload className="h-4 w-4"/> Importer les paramètres
          </Button>
        </CardContent>
      </Card>
    </div>
  );

  const renderContent = () => {
    switch (activeSection) {
      case "general": return renderGeneral();
      case "workflow": return renderWorkflow();
      case "ai": return renderAI();
      case "connectors": return renderConnectors();
      case "data": return renderData();
      case "users": return renderUsers();
      case "display": return renderDisplay();
      case "api": return renderAPI();
    }
  };

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-lg font-semibold">Paramètres</h1>
            <p className="text-xs text-muted-foreground">Configuration globale de BTP AI Suite</p>
          </div>
          <div className="flex items-center gap-2">
            {saved && (
              <span className="flex items-center gap-1 text-xs text-success">
                <CheckCircle className="h-3.5 w-3.5"/> Sauvegardé
              </span>
            )}
            <Button variant="outline" size="sm" className="h-8 gap-1" onClick={handleReset}>
              <RotateCcw className="h-3.5 w-3.5"/> Réinitialiser
            </Button>
            <Button size="sm" className="h-8 gap-1" onClick={handleSave}>
              <Save className="h-3.5 w-3.5"/> Sauvegarder
            </Button>
          </div>
        </div>
      </div>

      <div className="flex flex-1 overflow-hidden">
        <aside className="w-64 shrink-0 border-r border-border bg-surface overflow-y-auto scrollbar-thin">
          <nav className="p-2">
            {sections.map((section) => {
              const Icon = section.icon;
              const isActive = activeSection === section.id;
              return (
                <button
                  key={section.id}
                  onClick={() => setActiveSection(section.id)}
                  className={"flex w-full items-center gap-3 rounded-md px-3 py-2.5 text-left text-sm transition-colors " + (isActive ? "bg-border text-foreground" : "text-muted-foreground hover:bg-surface-elevated hover:text-foreground")}
                >
                  <Icon className="h-4 w-4 shrink-0"/>
                  <span className="flex-1 truncate">{section.label}</span>
                  {isActive && <ChevronRight className="h-3.5 w-3.5 text-muted-foreground"/>}
                </button>
              );
            })}
          </nav>
        </aside>

        <main className="flex-1 overflow-y-auto p-6 scrollbar-thin">
          <div className="mx-auto max-w-2xl">
            {renderContent()}
          </div>
        </main>
      </div>
    </div>
  );
}
