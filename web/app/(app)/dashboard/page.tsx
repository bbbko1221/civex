"use client";

import {useEffect} from "react";
import {useRouter} from "next/navigation";
import {useProject} from "@/components/providers/project-provider";
import {useAuth} from "@/lib/auth-context";
import CEODashboard from "./ceo/page";
import CDPDashboard from "./cdp/page";
import IngenieurDashboard from "./ingenieur/page";
import TechnicienDashboard from "./technicien/page";
import ServiceMarcheDashboard from "./service_marche/page";
import {FolderOpen} from "lucide-react";

export default function DashboardPage() {
  const {currentProject, isLoading} = useProject();
  const {user} = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!isLoading && !currentProject) {
      router.push("/projets");
    }
  }, [currentProject, isLoading, router]);

  if (isLoading) {
    return (
      <div className="flex h-full w-full items-center justify-center text-sm text-muted-foreground">
        Chargement du projet...
      </div>
    );
  }

  if (!currentProject) {
    return (
      <div className="flex h-full w-full flex-col items-center justify-center gap-4 text-center">
        <FolderOpen className="h-9 w-9 text-muted-foreground"/>
        <div>
          <h2 className="text-lg font-semibold">Aucun projet sélectionné</h2>
          <p className="text-sm text-muted-foreground">Créez un nouveau projet ou sélectionnez un projet existant depuis le menu du haut.</p>
        </div>
      </div>
    );
  }

  switch (user?.role) {
    case "ceo":
      return <CEODashboard />;
    case "cdp":
      return <CDPDashboard />;
    case "ingenieur":
      return <IngenieurDashboard />;
    case "technicien":
      return <TechnicienDashboard />;
    case "service_marche":
      return <ServiceMarcheDashboard />;
    default:
      return <CDPDashboard />;
  }
}
