"use client";

import {createContext, useContext, useEffect, useState} from "react";
import type {Project, ProjectStatus} from "@/lib/projects";

interface ProjectContextValue {
  projects: Project[];
  currentProject: Project | null;
  isLoading: boolean;
  loadProject: (projectId: string) => Promise<void>;
  createProject: (data: {nom: string; reference: string; maitre_ouvrage: string; lieu: string}) => Promise<Project>;
  deleteProject: (projectId: string, code: string) => Promise<boolean>;
  resetProject: () => Promise<void>;
  updateProjectBudget: (depenses: {poste: string; montant: number}[]) => void;
}

const ProjectContext = createContext<ProjectContextValue | null>(null);

const STORAGE_KEY = "btp_projects";
const CURRENT_PROJECT_KEY = "btp_current_project_id";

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

const demoProjects: Project[] = [
  {
    metadata: {
      id: "proj_demo_1",
      nom: "RN12 - Aménagement PK 12+000 → 18+500",
      reference: "RN12-2026",
      maitre_ouvrage: "Ministère de l'Équipement",
      lieu: "Région de Sidi Ifni",
      dateCreation: "2026-05-01",
      dateDebut: "2026-05-10",
      dateFinPrevue: "2026-11-30",
      statut: "en_cours",
      avancement: 62,
    },
    workflow: {
      etudes_preliminaires: {statut: "validé", dateDebut: "2026-05-01", dateFin: "2026-05-10"},
      topographie: {statut: "validé", dateDebut: "2026-05-11", dateFin: "2026-05-20"},
      trace_en_plan: {statut: "validé", dateDebut: "2026-05-21", dateFin: "2026-06-01"},
      profil_en_long: {statut: "validé", dateDebut: "2026-06-02", dateFin: "2026-06-15"},
      profil_en_travers: {statut: "en_cours", dateDebut: "2026-06-16"},
      cubatures_metres: {statut: "en_attente"},
      estimation_devis: {statut: "en_attente"},
      appel_d_offres: {statut: "non_demarre"},
      execution_suivi: {statut: "non_demarre"},
      reception_cloture: {statut: "non_demarre"},
    },
    fichiers: [
      {id: "f1", nom: "LEV_TOPO_2026.dwg", type: "dwg", tailleKo: 2355, dateAjout: "2026-05-12"},
      {id: "f2", nom: "points_topo.csv", type: "csv", tailleKo: 156, dateAjout: "2026-05-13"},
    ],
    plans: [
      {id: "p1", nom: "Tracé en plan - Variante 1", type: "trace", dateGeneration: "2026-05-28"},
      {id: "p2", nom: "Profil en long", type: "profil_long", dateGeneration: "2026-06-10"},
      {id: "p3", nom: "MNT RN12", type: "mnt", dateGeneration: "2026-05-18"},
    ],
    budget: {
      budgetPrevu: 12500000,
      budgetRealise: 7750000,
      depenses: [
        {poste: "Terrassement", montant: 3200000},
        {poste: "Chaussée", montant: 2800000},
        {poste: "Études", montant: 1200000},
        {poste: "Divers", montant: 550000},
      ],
      margePrevue: 15,
    },
    notifications: ["Retard livraison matériaux - 3 jours"],
  },
  {
    metadata: {
      id: "proj_demo_2",
      nom: "RN13 - Élargissement chaussée",
      reference: "RN13-2026",
      maitre_ouvrage: "Ministère de l'Équipement",
      lieu: "Région de Tiznit",
      dateCreation: "2026-04-15",
      dateDebut: "2026-06-01",
      dateFinPrevue: "2026-12-15",
      statut: "en_cours",
      avancement: 45,
    },
    workflow: {
      etudes_preliminaires: {statut: "validé", dateDebut: "2026-04-15", dateFin: "2026-04-30"},
      topographie: {statut: "validé", dateDebut: "2026-05-01", dateFin: "2026-05-15"},
      trace_en_plan: {statut: "en_cours", dateDebut: "2026-05-16"},
      profil_en_long: {statut: "non_demarre"},
      profil_en_travers: {statut: "non_demarre"},
      cubatures_metres: {statut: "non_demarre"},
      estimation_devis: {statut: "non_demarre"},
      appel_d_offres: {statut: "non_demarre"},
      execution_suivi: {statut: "non_demarre"},
      reception_cloture: {statut: "non_demarre"},
    },
    fichiers: [
      {id: "f3", nom: "RN13_topo.dxf", type: "dxf", tailleKo: 1840, dateAjout: "2026-05-05"},
    ],
    plans: [],
    budget: {
      budgetPrevu: 8200000,
      budgetRealise: 2100000,
      depenses: [
        {poste: "Études", montant: 800000},
        {poste: "Terrassement", montant: 1300000},
      ],
      margePrevue: 12,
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
        const parsed = JSON.parse(stored) as Project[];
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
    setIsLoading(true);
    await new Promise((resolve) => setTimeout(resolve, 250));

    const project = projects.find((p) => p.metadata.id === projectId) ?? null;
    setCurrentProject(project);
    persist(projects, project);
    setIsLoading(false);
  };

  const createProject = async (data: {nom: string; reference: string; maitre_ouvrage: string; lieu: string}) => {
    setIsLoading(true);
    await new Promise((resolve) => setTimeout(resolve, 400));

    const nouveau = emptyProject(data);
    const updated = [nouveau, ...projects];

    setProjects(updated);
    setCurrentProject(nouveau);
    persist(updated, nouveau);
    setIsLoading(false);

    return nouveau;
  };

  const deleteProject = async (projectId: string, code: string): Promise<boolean> => {
    const CODE_CONFIDENTIEL = "1234";
    if (code !== CODE_CONFIDENTIEL) {
      return false;
    }

    setIsLoading(true);
    await new Promise((resolve) => setTimeout(resolve, 300));

    const updated = projects.filter((p) => p.metadata.id !== projectId);
    setProjects(updated);

    if (currentProject?.metadata.id === projectId) {
      const next = updated.length > 0 ? updated[0] : null;
      setCurrentProject(next);
      persist(updated, next);
    } else {
      persist(updated, currentProject);
    }

    setIsLoading(false);
    return true;
  };

  const resetProject = async () => {
    setIsLoading(true);
    await new Promise((resolve) => setTimeout(resolve, 200));

    const vide: Project[] = [];
    setProjects(vide);
    setCurrentProject(null);
    sessionStorage.removeItem(STORAGE_KEY);
    sessionStorage.removeItem(CURRENT_PROJECT_KEY);
    setIsLoading(false);
  };

  const updateProjectBudget = (depenses: {poste: string; montant: number}[]) => {
    setCurrentProject((prev) => {
      if (!prev) return prev;

      const updated: Project = {
        ...prev,
        budget: {
          ...prev.budget,
          depenses,
          budgetRealise: depenses.reduce((sum, d) => sum + d.montant, 0),
        },
      };

      setProjects((all) => {
        const next = all.map((p) => (p.metadata.id === updated.metadata.id ? updated : p));
        persist(next, updated);
        return next;
      });

      return updated;
    });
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
