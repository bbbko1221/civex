"use client";

import {createContext, useContext, useState, useCallback, useEffect} from "react";
import type {UserRole} from "@/lib/auth";
import type {Project} from "@/lib/projects";

export interface DBUser {
  id: string;
  email: string;
  name: string;
  role: UserRole;
  avatar: string;
  isOnline: boolean;
  lastActive: string;
  lastAction: string;
  currentPage: string;
  sessionStart: string;
  actionsCount: number;
  createdAt: string;
  isActive: boolean;
  phone?: string;
  department?: string;
}

export interface DBActivity {
  id: string;
  userId: string;
  action: string;
  page: string;
  timestamp: string;
  metadata?: Record<string, unknown>;
}

export interface DBProject {
  id: string;
  nom: string;
  reference: string;
  maitre_ouvrage: string;
  lieu: string;
  statut: string;
  avancement: number;
  dateCreation: string;
  dateDebut: string;
  dateFinPrevue: string;
  budgetPrevu: number;
  budgetRealise: number;
}

export interface DBMCPConnector {
  id: string;
  name: string;
  description: string;
  status: "connected" | "disconnected" | "error";
  lastPing: string;
  version: string;
  enabled: boolean;
}

export interface DBSettings {
  key: string;
  value: unknown;
  category: string;
  updatedAt: string;
  updatedBy: string;
}

interface DatabaseContextValue {
  users: DBUser[];
  activities: DBActivity[];
  projects: DBProject[];
  connectors: DBMCPConnector[];
  settings: DBSettings[];
  isConnected: boolean;
  lastSync: string;
  query: <T>(collection: string, filter?: Record<string, unknown>) => Promise<T[]>;
  insert: <T>(collection: string, data: T) => Promise<T>;
  update: <T>(collection: string, id: string, data: Partial<T>) => Promise<T>;
  remove: (collection: string, id: string) => Promise<boolean>;
  sync: () => Promise<void>;
}

const DatabaseContext = createContext<DatabaseContextValue | null>(null);

const STORAGE_KEY = "btp_database";

const defaultUsers: DBUser[] = [
  {id: "1", email: "ahmed@btp-suite.ma", name: "ahmed_ceo", role: "ceo", avatar: "AC", isOnline: true, lastActive: "À l'instant", lastAction: "Consultation dashboard", currentPage: "/dashboard/ceo", sessionStart: "08:30", actionsCount: 47, createdAt: "2026-01-15", isActive: true, phone: "+212 6 00 00 00 01", department: "Direction"},
  {id: "2", email: "fatima@btp-suite.ma", name: "fatima_cdp", role: "cdp", avatar: "FC", isOnline: true, lastActive: "Il y a 3 min", lastAction: "Validation jalon", currentPage: "/workflow/etape/topographie", sessionStart: "08:15", actionsCount: 63, createdAt: "2026-01-20", isActive: true, phone: "+212 6 00 00 00 02", department: "Projets"},
  {id: "3", email: "karim@btp-suite.ma", name: "karim_ingenieur", role: "ingenieur", avatar: "KI", isOnline: true, lastActive: "Il y a 1 min", lastAction: "Calcul profil", currentPage: "/workflow/etape/profil-en-long", sessionStart: "07:45", actionsCount: 89, createdAt: "2026-02-01", isActive: true, phone: "+212 6 00 00 00 03", department: "Études"},
  {id: "4", email: "youssef@btp-suite.ma", name: "youssef_technicien", role: "technicien", avatar: "YT", isOnline: false, lastActive: "Il y a 25 min", lastAction: "Import fichier", currentPage: "/workflow/etape/topographie", sessionStart: "08:00", actionsCount: 34, createdAt: "2026-02-10", isActive: true, phone: "+212 6 00 00 00 04", department: "Terrain"},
  {id: "5", email: "samira@btp-suite.ma", name: "samira_marche", role: "service_marche", avatar: "SM", isOnline: false, lastActive: "Il y a 1 h", lastAction: "Rédaction CCTP", currentPage: "/workflow/etape/appel-d-offres", sessionStart: "07:30", actionsCount: 52, createdAt: "2026-02-15", isActive: true, phone: "+212 6 00 00 00 05", department: "Marchés"},
  {id: "6", email: "omar@btp-suite.ma", name: "omar_cdp", role: "cdp", avatar: "OC", isOnline: false, lastActive: "Il y a 2 h", lastAction: "Clôture projet", currentPage: "/projets", sessionStart: "Hier", actionsCount: 28, createdAt: "2026-03-01", isActive: true, phone: "+212 6 00 00 00 06", department: "Projets"},
];

const defaultActivities: DBActivity[] = [
  {id: "a1", userId: "1", action: "Consultation dashboard", page: "/dashboard/ceo", timestamp: "2026-08-28T09:42:00Z"},
  {id: "a2", userId: "2", action: "Validation jalon Topographie", page: "/workflow/etape/topographie", timestamp: "2026-08-28T09:39:00Z"},
  {id: "a3", userId: "3", action: "Calcul profil en long", page: "/workflow/etape/profil-en-long", timestamp: "2026-08-28T09:41:00Z"},
  {id: "a4", userId: "4", action: "Import fichier LEV_TOPO.dwg", page: "/workflow/etape/topographie", timestamp: "2026-08-28T09:17:00Z"},
  {id: "a5", userId: "5", action: "Rédaction CCTP", page: "/workflow/etape/appel-d-offres", timestamp: "2026-08-28T08:45:00Z"},
  {id: "a6", userId: "1", action: "Validation budget RN12", page: "/validation", timestamp: "2026-08-28T09:35:00Z"},
  {id: "a7", userId: "2", action: "Consultation portefeuille", page: "/dashboard/cdp", timestamp: "2026-08-28T09:30:00Z"},
  {id: "a8", userId: "3", action: "Génération MNT", page: "/workflow/etape/topographie", timestamp: "2026-08-28T09:25:00Z"},
];

const defaultProjects: DBProject[] = [
  {id: "proj_demo_1", nom: "RN12 - Aménagement PK 12+000 → 18+500", reference: "RN12-2026", maitre_ouvrage: "Ministère de l'Équipement", lieu: "Région de Sidi Ifni", statut: "en_cours", avancement: 62, dateCreation: "2026-05-01", dateDebut: "2026-05-10", dateFinPrevue: "2026-11-30", budgetPrevu: 12500000, budgetRealise: 7750000},
  {id: "proj_demo_2", nom: "RN13 - Élargissement chaussée", reference: "RN13-2026", maitre_ouvrage: "Ministère de l'Équipement", lieu: "Région de Tiznit", statut: "en_cours", avancement: 45, dateCreation: "2026-04-15", dateDebut: "2026-06-01", dateFinPrevue: "2026-12-15", budgetPrevu: 8200000, budgetRealise: 2100000},
];

const defaultConnectors: DBMCPConnector[] = [
  {id: "autocad", name: "AutoCAD / Civil 3D MCP", description: "Conception et dessin assisté", status: "connected", lastPing: "Il y a 30 s", version: "2024.2", enabled: true},
  {id: "covadis", name: "Covadis MCP", description: "Calculs topographiques et VRD", status: "connected", lastPing: "Il y a 1 min", version: "16.0", enabled: true},
  {id: "revit", name: "Revit MCP", description: "Modélisation BIM", status: "disconnected", lastPing: "Il y a 2 h", version: "2024.1", enabled: false},
  {id: "excel", name: "Excel MCP", description: "Tableurs et calculs", status: "connected", lastPing: "Il y a 45 s", version: "16.0", enabled: true},
  {id: "openclaw", name: "OpenClaw MCP", description: "Assistant IA", status: "connected", lastPing: "Il y a 10 s", version: "2.0", enabled: true},
  {id: "files", name: "Fichiers & OS MCP", description: "Gestion de fichiers", status: "connected", lastPing: "Il y a 20 s", version: "1.0", enabled: true},
];

export function DatabaseProvider({children}: { children: React.ReactNode }) {
  const [users, setUsers] = useState<DBUser[]>(defaultUsers);
  const [activities, setActivities] = useState<DBActivity[]>(defaultActivities);
  const [projects, setProjects] = useState<DBProject[]>(defaultProjects);
  const [connectors, setConnectors] = useState<DBMCPConnector[]>(defaultConnectors);
  const [isConnected, setIsConnected] = useState(true);
  const [lastSync, setLastSync] = useState<string>(new Date().toLocaleTimeString("fr-FR"));

  useEffect(() => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored) {
        const parsed = JSON.parse(stored);
        if (parsed.users) setUsers(parsed.users);
        if (parsed.activities) setActivities(parsed.activities);
        if (parsed.projects) setProjects(parsed.projects);
        if (parsed.connectors) setConnectors(parsed.connectors);
      }
    } catch {
      // ignore
    }
  }, []);

  const persist = useCallback((data: {users: DBUser[]; activities: DBActivity[]; projects: DBProject[]; connectors: DBMCPConnector[]}) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
  }, []);

  const query = useCallback(async <T,>(collection: string, filter?: Record<string, unknown>): Promise<T[]> => {
    await new Promise((r) => setTimeout(r, 50));
    let data: unknown[] = [];
    switch (collection) {
      case "users": data = users; break;
      case "activities": data = activities; break;
      case "projects": data = projects; break;
      case "connectors": data = connectors; break;
      default: data = [];
    }
    if (filter) {
      data = data.filter((item) =>
        Object.entries(filter).every(([key, value]) => (item as Record<string, unknown>)[key] === value)
      );
    }
    return data as T[];
  }, [users, activities, projects, connectors]);

  const insert = useCallback(async <T,>(collection: string, data: T): Promise<T> => {
    await new Promise((r) => setTimeout(r, 50));
    switch (collection) {
      case "users":
        setUsers((prev) => {
          const next = [...prev, data as DBUser];
          persist({users: next, activities, projects, connectors});
          return next;
        });
        break;
      case "activities":
        setActivities((prev) => {
          const next = [...prev, data as DBActivity];
          persist({users, activities: next, projects, connectors});
          return next;
        });
        break;
    }
    return data;
  }, [users, activities, projects, connectors, persist]);

  const update = useCallback(async <T,>(collection: string, id: string, data: Partial<T>): Promise<T> => {
    await new Promise((r) => setTimeout(r, 50));
    switch (collection) {
      case "users":
        setUsers((prev) => {
          const next = prev.map((item) => (item.id === id ? {...item, ...data} : item));
          persist({users: next, activities, projects, connectors});
          return next;
        });
        break;
      case "connectors":
        setConnectors((prev) => {
          const next = prev.map((item) => (item.id === id ? {...item, ...data} : item));
          persist({users, activities, projects, connectors: next});
          return next;
        });
        break;
    }
    return data as T;
  }, [users, activities, projects, connectors, persist]);

  const remove = useCallback(async (collection: string, id: string): Promise<boolean> => {
    await new Promise((r) => setTimeout(r, 50));
    switch (collection) {
      case "users":
        setUsers((prev) => {
          const next = prev.filter((item) => item.id !== id);
          persist({users: next, activities, projects, connectors});
          return next;
        });
        break;
    }
    return true;
  }, [activities, projects, connectors, persist]);

  const sync = useCallback(async () => {
    await new Promise((r) => setTimeout(r, 500));
    setIsConnected(true);
    setLastSync(new Date().toLocaleTimeString("fr-FR"));
  }, []);

  return (
    <DatabaseContext.Provider value={{users, activities, projects, connectors, settings: [], isConnected, lastSync, query, insert, update, remove, sync}}>
      {children}
    </DatabaseContext.Provider>
  );
}

export function useDatabase() {
  const context = useContext(DatabaseContext);
  if (!context) throw new Error("useDatabase must be used within DatabaseProvider");
  return context;
}
