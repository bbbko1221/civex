export type UserRole = "ceo" | "cdp" | "ingenieur" | "technicien" | "service_marche";

export interface User {
  id: string;
  email: string;
  name: string;
  role: UserRole;
  avatar?: string;
}
