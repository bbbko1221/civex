"use client";

import {createContext, useContext, useEffect, useState} from "react";
import type {Project, ProjectStatus} from "@/lib/projects";

interface ProjectContextValue {
  projects: Project[];
  currentProject: Project | null;
  isLoading: boolean;
  loadProject: (projectId: string) => Promise<void>;
  createProject: (data: {nom: string; reference: string; maitre_ouvrage: string; lieu: string}) => Promise<Project>;
  deleteProject: (projectId: string) => Promise<void>;
  resetProject: () => Promise<void>;
  updateProjectBudget: (depenses: {poste: string; montant: number}[]) => void;
}

const ProjectContext = createContext<ProjectContextValue | null>(null);

// Clés versionnées : les anciennes données de démonstration ne sont pas réhydratées.
const STORAGE_KEY = "btp_local_projects_v2";
const CURRENT_PROJECT_KEY = "btp_local_current_project_id_v2";

const emptyWorkflow = () => ({
  etudes_preliminaires: {statut: "non_demarre" as ProjectStatus},
  topographie: {statut: "non_demarre" as ProjectStatus},
  trace_en_plan: {statut: "non_demarre" as ProjectStatus},
  profil_en_long: {statut: "non_demarre" as ProjectStatus},
  profil_en_travers: {statut: "non_demarre" as ProjectStatus},
  cubatures_metres: {statut: "non_demarre" as ProjectStatus},
  estimation_devis: {statut: "non_demarre" as ProjectStatus},
  appel_d_offres: {statut: "non_demarre" as ProjectStatus},
  execution_suivi: {statut: "non_demarre" as ProjectStatus},
  reception_cloture: {statut: "non_demarre" as ProjectStatus},
});

const emptyProject = (data: {nom: string; reference: string; maitre_ouvrage: string; lieu: string}): Project => ({
  metadata: {
    id: `proj_${Date.now()}`,
    nom: data.nom,
    reference: data.reference,
    maitre_ouvrage: data.maitre_ouvrage,
    lieu: data.lieu,
    dateCreation: new Date().toISOString().split("T")[0],
    dateDebut: "",
    dateFinPrevue: "",
    statut: "draft",
    avancement: 0,
  },
  workflow: emptyWorkflow(),
  fichiers: [],
  plans: [],
  budget: {
    budgetPrevu: 0,
    budgetRealise: 0,
    depenses: [],
    margePrevue: 0,
  },
  notifications: [],
});

// Un seul projet de démonstration. Il affiche les données de test du projet
// 1 de la base (14 points topographiques + 1 tracé), toujours étiquetées
// « démonstration ». Aucune valeur n'est présentée comme un marché réel.
const demoProjects: Project[] = [
  {
    metadata: {
      id: "proj_demo_1",
      nom: "Démonstration (projet de test 1)",
      reference: "DEMO",
      maitre_ouvrage: "Aucun (démonstration)",
      lieu: "Aucun (démonstration)",
      dateCreation: new Date().toISOString().split("T")[0],
      dateDebut: "",
      dateFinPrevue: "",
      statut: "draft",
      avancement: 0,
      isDemo: true,
      sourceProjectId: 1,
    },
    workflow: emptyWorkflow(),
    fichiers: [],
    plans: [],
    budget: {
      budgetPrevu: 0,
      budgetRealise: 0,
      depenses: [],
      margePrevue: 0,
    },
    notifications: [],
  },
];

export function ProjectProvider({children}: { children: React.ReactNode }) {
  const [projects, setProjects] = useState<Project[]>(demoProjects);
  const [currentProject, setCurrentProject] = useState<Project | null>(demoProjects[0] ?? null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    try {
      const stored = sessionStorage.getItem(STORAGE_KEY);
      const storedId = sessionStorage.getItem(CURRENT_PROJECT_KEY);

      if (stored) {
        // Normalise le projet de démonstration : même restauré depuis une
        // ancienne session, il reste relié au projet de test 1 de la base.
        const parsed = (JSON.parse(stored) as Project[]).map((project) =>
          project.metadata.id === "proj_demo_1"
            ? {...project, metadata: {...project.metadata, isDemo: true, sourceProjectId: 1}}
            : project,
        );
        setProjects(parsed);

        if (storedId) {
          const found = parsed.find((p) => p.metadata.id === storedId) ?? parsed[0] ?? null;
          setCurrentProject(found);
        } else {
          setCurrentProject(parsed[0] ?? null);
        }
      }
    } catch {
      sessionStorage.removeItem(STORAGE_KEY);
      sessionStorage.removeItem(CURRENT_PROJECT_KEY);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const persist = (all: Project[], current: Project | null) => {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(all));
    if (current) {
      sessionStorage.setItem(CURRENT_PROJECT_KEY, current.metadata.id);
    } else {
      sessionStorage.removeItem(CURRENT_PROJECT_KEY);
    }
  };

  const loadProject = async (projectId: string) => {
    const project = projects.find((p) => p.metadata.id === projectId) ?? null;
    setCurrentProject(project);
    persist(projects, project);
  };

  const createProject = async (data: {nom: string; reference: string; maitre_ouvrage: string; lieu: string}) => {
    const nouveau = emptyProject(data);
    const updated = [nouveau, ...projects];

    setProjects(updated);
    setCurrentProject(nouveau);
    persist(updated, nouveau);

    return nouveau;
  };

  // Aucun « code confidentiel » côté navigateur : l'autorisation réelle sera
  // vérifiée par le serveur en phase 1. Ici on ne retire qu'un brouillon local.
  const deleteProject = async (projectId: string): Promise<void> => {
    const updated = projects.filter((p) => p.metadata.id !== projectId);
    setProjects(updated);

    if (currentProject?.metadata.id === projectId) {
      const next = updated.length > 0 ? updated[0] : null;
      setCurrentProject(next);
      persist(updated, next);
    } else {
      persist(updated, currentProject);
    }
  };

  const resetProject = async () => {
    setProjects([]);
    setCurrentProject(null);
    sessionStorage.removeItem(STORAGE_KEY);
    sessionStorage.removeItem(CURRENT_PROJECT_KEY);
  };

  const updateProjectBudget = (depenses: {poste: string; montant: number}[]) => {
    if (!currentProject) return;
    const updated: Project = {
      ...currentProject,
      budget: {
        ...currentProject.budget,
        depenses,
        budgetRealise: depenses.reduce((sum, d) => sum + d.montant, 0),
      },
    };
    const next = projects.map((p) => (p.metadata.id === updated.metadata.id ? updated : p));
    setCurrentProject(updated);
    setProjects(next);
    persist(next, updated);
  };

  return (
    <ProjectContext.Provider value={{projects, currentProject, isLoading, loadProject, createProject, deleteProject, resetProject, updateProjectBudget}}>
      {children}
    </ProjectContext.Provider>
  );
}

export function useProject() {
  const context = useContext(ProjectContext);
  if (!context) throw new Error("useProject must be used within ProjectProvider");
  return context;
}
