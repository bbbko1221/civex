export type UserRole = "ceo" | "cdp" | "ingenieur" | "technicien" | "service_marche";

export const roleLabels: Record<UserRole, string> = {
  ceo: "CEO / Directeur",
  cdp: "Chef de Projet",
  ingenieur: "Ingénieur d'Études",
  technicien: "Technicien / Projeteur",
  service_marche: "Service Marché",
};

export const roleDescriptions: Record<UserRole, string> = {
  ceo: "Vue macro, rentabilité, validation des budgets et des appels d'offres",
  cdp: "Pilotage projet, affectation des tâches, validation des jalons",
  ingenieur: "Calculs complexes, conformité aux normes, conception",
  technicien: "Données brutes, routines d'automatisation, ajustements détail",
  service_marche: "Marchés publics, AO, soumissions, contrats",
};

export function hasPageAccess(role: UserRole, page: string): boolean {
  const permissions: Record<UserRole, string[]> = {
    ceo: ["dashboard", "projets", "workflow", "validation", "finance", "ao", "execution", "cloture", "documents"],
    cdp: ["dashboard", "projets", "workflow", "validation", "execution", "documents"],
    ingenieur: ["dashboard", "projets", "workflow", "validation", "topographie", "conception", "documents"],
    technicien: ["dashboard", "projets", "workflow", "topographie", "import", "mcp", "documents"],
    service_marche: ["dashboard", "projets", "workflow", "validation", "ao", "soumissions", "contrats", "execution", "documents"],
  };
  return permissions[role]?.includes(page) ?? false;
}

export function getDashboardPath(role: UserRole): string {
  return `/dashboard/${role}`;
}

export function getRoleColor(role: UserRole): string {
  const colors: Record<UserRole, string> = {
    ceo: "text-purple",
    cdp: "text-primary",
    ingenieur: "text-success",
    technicien: "text-warning",
    service_marche: "text-cyan",
  };
  return colors[role] ?? "text-muted-foreground";
}

export function getRoleBadgeVariant(role: UserRole): "default" | "secondary" | "success" | "warning" | "purple" | "cyan" {
  const variants: Record<UserRole, "default" | "secondary" | "success" | "warning" | "purple" | "cyan"> = {
    ceo: "purple",
    cdp: "default",
    ingenieur: "success",
    technicien: "warning",
    service_marche: "cyan",
  };
  return variants[role] ?? "default";
}
