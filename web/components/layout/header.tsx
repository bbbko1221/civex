"use client";

import {useEffect, useRef, useState} from "react";
import {ChevronDown, Search, CheckCircle} from "lucide-react";
import {Input} from "@/components/ui/input";
import {Badge} from "@/components/ui/badge";
import {Button} from "@/components/ui/button";
import {useProject} from "@/components/providers/project-provider";
import {CreateProjectModal} from "@/components/projects/create-project-modal";
import {useAuth} from "@/lib/auth-context";
import {roleLabels, getRoleBadgeVariant} from "@/lib/rbac";

export function Header() {
  const {currentProject, projects, loadProject} = useProject();
  const {user} = useAuth();
  const [isProjectMenuOpen, setIsProjectMenuOpen] = useState(false);
  const projectMenuRef = useRef<HTMLDivElement | null>(null);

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
            {currentProject ? currentProject.metadata.nom : "Aucun projet"}
            <ChevronDown className="h-3.5 w-3.5"/>
          </Button>

          {isProjectMenuOpen && (
            <div className="absolute top-full left-0 z-50 mt-1 w-72 rounded-md border border-border bg-surface-elevated shadow-lg">
              <div className="p-1">
                {projects.length === 0 && (
                  <p className="px-3 py-2 text-xs text-muted-foreground">Aucun projet</p>
                )}
                {projects.map((project) => (
                  <button
                    key={project.metadata.id}
                    onClick={() => {
                      loadProject(project.metadata.id);
                      setIsProjectMenuOpen(false);
                    }}
                    className={`flex w-full flex-col gap-0.5 rounded-md px-3 py-2 text-left text-xs transition-colors hover:bg-border/40 ${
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

      <div className="flex items-center gap-4">
        <div className="relative">
          <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground"/>
          <Input
            type="search"
            placeholder="Rechercher..."
            aria-label="Rechercher"
            className="h-9 w-64 pl-9"
          />
        </div>

        <Badge variant="success" className="gap-1">
          <CheckCircle className="h-3.5 w-3.5"/>
          <span>IA Connectée</span>
        </Badge>

        <Button variant="outline" size="sm" className="h-8 text-xs" onClick={() => alert("OpenClaw - à connecter")}>
          OpenClaw
        </Button>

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
