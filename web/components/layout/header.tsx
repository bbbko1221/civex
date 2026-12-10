"use client";

import {useEffect, useRef, useState} from "react";
import {ChevronDown, Search, CheckCircle, Sun, Moon, Languages} from "lucide-react";
import {Input} from "@/components/ui/input";
import {Badge} from "@/components/ui/badge";
import {Button} from "@/components/ui/button";
import {useProject} from "@/components/providers/project-provider";
import {CreateProjectModal} from "@/components/projects/create-project-modal";
import {NotificationsBell} from "@/components/layout/notifications-bell";
import {useAuth} from "@/lib/auth-context";
import {roleLabels} from "@/lib/rbac";
import {useSettings} from "@/lib/settings-context";
import {useI18n, type Lang} from "@/lib/i18n";

export function Header() {
  const {currentProject, projects, loadProject} = useProject();
  const {user} = useAuth();
  const {settings, updateSetting} = useSettings();
  const {t} = useI18n();
  const [isProjectMenuOpen, setIsProjectMenuOpen] = useState(false);
  const [showOpenclawHint, setShowOpenclawHint] = useState(false);
  const projectMenuRef = useRef<HTMLDivElement | null>(null);

  const isDark = settings.theme !== "light";

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (projectMenuRef.current && !projectMenuRef.current.contains(event.target as Node)) {
        setIsProjectMenuOpen(false);
      }
    }

    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  return (
    <header className="flex h-14 items-center justify-between border-b border-border bg-surface px-6">
      <div className="flex items-center gap-2">
        <div className="relative" ref={projectMenuRef}>
          <Button
            variant="ghost"
            className="h-8 gap-1 px-2 text-xs font-medium"
            onClick={() => setIsProjectMenuOpen((prev) => !prev)}
          >
            {currentProject ? currentProject.metadata.nom : t("common.noProject")}
            <ChevronDown className="h-3.5 w-3.5"/>
          </Button>

          {isProjectMenuOpen && (
            <div className="absolute start-0 top-full z-50 mt-1 w-72 rounded-md border border-border bg-surface-elevated shadow-lg">
              <div className="p-1">
                {projects.length === 0 && (
                  <p className="px-3 py-2 text-xs text-muted-foreground">{t("common.noProject")}</p>
                )}
                {projects.map((project) => (
                  <button
                    key={project.metadata.id}
                    onClick={() => {
                      loadProject(project.metadata.id);
                      setIsProjectMenuOpen(false);
                    }}
                    className={`flex w-full flex-col gap-0.5 rounded-md px-3 py-2 text-start text-xs transition-colors hover:bg-border/40 ${
                      currentProject?.metadata.id === project.metadata.id ? "bg-border/60" : ""
                    }`}
                  >
                    <span className="font-medium">{project.metadata.nom}</span>
                    <span className="text-muted-foreground">
                      {project.metadata.reference} • {project.metadata.statut.replace("_", " ")}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        <CreateProjectModal />
      </div>

      <div className="flex items-center gap-3">
        <div className="relative">
          <Search className="absolute start-2.5 top-2.5 h-4 w-4 text-muted-foreground"/>
          <Input
            type="search"
            placeholder={t("common.search")}
            aria-label={t("common.search")}
            className="h-9 w-56 ps-9"
          />
        </div>

        <Badge variant="success" className="hidden gap-1 lg:inline-flex">
          <CheckCircle className="h-3.5 w-3.5"/>
          <span>{t("header.openclaw")}</span>
        </Badge>

        <div className="relative">
          <Button
            variant="outline"
            size="sm"
            className="h-8 text-xs"
            aria-describedby={showOpenclawHint ? "openclaw-hint" : undefined}
            onClick={() => setShowOpenclawHint((prev) => !prev)}
          >
            {t("header.openclaw")}
          </Button>
          {showOpenclawHint && (
            <p
              id="openclaw-hint"
              role="status"
              className="absolute end-0 top-full z-50 mt-1 w-64 rounded-md border border-border bg-surface-elevated px-3 py-2 text-xs text-muted-foreground shadow-lg"
            >
              {t("header.openclawHint")}
            </p>
          )}
        </div>

        <NotificationsBell />

        <Button
          variant="ghost"
          size="icon"
          className="h-8 w-8"
          data-testid="theme-toggle"
          aria-label={t("common.theme")}
          title={t("common.theme")}
          onClick={() => updateSetting("theme", isDark ? "light" : "dark")}
        >
          {isDark ? <Sun className="h-4 w-4"/> : <Moon className="h-4 w-4"/>}
        </Button>

        <label className="flex items-center gap-1 rounded-md border border-border bg-surface-elevated px-2 py-1" title={t("common.language")}>
          <Languages className="h-4 w-4 text-muted-foreground"/>
          <span className="sr-only">{t("common.language")}</span>
          <select
            data-testid="language-select"
            aria-label={t("common.language")}
            value={settings.language}
            onChange={(event) => updateSetting("language", event.target.value as Lang)}
            className="bg-transparent text-xs text-foreground focus:outline-none"
          >
            <option value="fr">Français</option>
            <option value="ar">العربية</option>
            <option value="en">English</option>
          </select>
        </label>

        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-xs font-semibold text-primary">
            {user?.avatar ?? "U"}
          </div>
          <div className="hidden text-xs md:block">
            <p className="font-medium">{user?.name ?? "Utilisateur"}</p>
            <p className="text-muted-foreground">{user?.role ? roleLabels[user.role] : ""}</p>
          </div>
        </div>
      </div>
    </header>
  );
}
