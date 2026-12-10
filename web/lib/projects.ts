export type ProjectStatus = "draft" | "non_demarre" | "en_cours" | "en_attente" | "validé" | "cloture";

export interface ProjectMetadata {
  id: string;
  nom: string;
  reference: string;
  maitre_ouvrage: string;
  lieu: string;
  dateCreation: string;
  dateDebut: string;
  dateFinPrevue: string;
  statut: ProjectStatus;
  avancement: number;
  /** Projet de démonstration : ses données proviennent de la base, mais sont étiquetées. */
  isDemo?: boolean;
  /** Identifiant numérique du projet en base dont ce brouillon affiche les données. */
  sourceProjectId?: number;
}

export interface ProjectWorkflowState {
  [key: string]: {
    statut: ProjectStatus;
    dateDebut?: string;
    dateFin?: string;
  };
}

export interface ProjectFile {
  id: string;
  nom: string;
  type: "dxf" | "csv" | "txt" | "pdf" | "docx" | "xlsx" | "dwg" | "image";
  tailleKo: number;
  dateAjout: string;
  url?: string;
}

export interface ProjectPlan {
  id: string;
  nom: string;
  type: "plan" | "profil_long" | "profil_travers" | "mnt" | "trace" | "vue_3d";
  dateGeneration: string;
  donnees?: unknown;
}

export interface ProjectBudget {
  budgetPrevu: number;
  budgetRealise: number;
  depenses: {poste: string; montant: number}[];
  margePrevue: number;
}

export interface Project {
  metadata: ProjectMetadata;
  workflow: ProjectWorkflowState;
  fichiers: ProjectFile[];
  plans: ProjectPlan[];
  budget: ProjectBudget;
  notifications: string[];
}
