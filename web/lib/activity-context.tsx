"use client";

import {createContext, useContext, useEffect, useState, useCallback} from "react";
import type {UserRole} from "./auth";

export interface UserActivity {
  id: string;
  userId: string;
  userName: string;
  userRole: UserRole;
  avatar: string;
  isOnline: boolean;
  lastActive: string;
  lastAction: string;
  currentPage: string;
  sessionStart: string;
  actionsCount: number;
  recentActions: {time: string; action: string; page: string}[];
}

interface ActivityContextValue {
  users: UserActivity[];
  currentUserActivity: UserActivity | null;
  trackAction: (action: string, page: string) => void;
  updatePresence: (isOnline: boolean) => void;
}

const ActivityContext = createContext<ActivityContextValue | null>(null);

const STORAGE_KEY = "btp_user_activity";

const demoUsers: UserActivity[] = [
  {
    id: "u1",
    userId: "1",
    userName: "ahmed_ceo",
    userRole: "ceo",
    avatar: "AC",
    isOnline: true,
    lastActive: "À l'instant",
    lastAction: "Consultation dashboard macro",
    currentPage: "/dashboard/ceo",
    sessionStart: "08:30",
    actionsCount: 47,
    recentActions: [
      {time: "09:42", action: "Consultation dashboard", page: "/dashboard/ceo"},
      {time: "09:35", action: "Validation budget RN12", page: "/validation"},
      {time: "09:20", action: "Export rapport PDF", page: "/workflow/etape/profil-en-travers"},
      {time: "09:10", action: "Modification paramètres", page: "/parametres"},
      {time: "08:45", action: "Ouverture projet RN12", page: "/projets"},
    ],
  },
  {
    id: "u2",
    userId: "2",
    userName: "fatima_cdp",
    userRole: "cdp",
    avatar: "FC",
    isOnline: true,
    lastActive: "Il y a 3 min",
    lastAction: "Validation jalon Topographie",
    currentPage: "/workflow/etape/topographie",
    sessionStart: "08:15",
    actionsCount: 63,
    recentActions: [
      {time: "09:39", action: "Validation jalon", page: "/workflow/etape/topographie"},
      {time: "09:30", action: "Consultation portefeuille", page: "/dashboard/cdp"},
      {time: "09:15", action: "Affectation tâche", page: "/workflow/etape/trace-en-plan"},
      {time: "08:50", action: "Import fichier topo", page: "/projets"},
      {time: "08:15", action: "Connexion", page: "/login"},
    ],
  },
  {
    id: "u3",
    userId: "3",
    userName: "karim_ingenieur",
    userRole: "ingenieur",
    avatar: "KI",
    isOnline: true,
    lastActive: "Il y a 1 min",
    lastAction: "Calcul profil en long",
    currentPage: "/workflow/etape/profil-en-long",
    sessionStart: "07:45",
    actionsCount: 89,
    recentActions: [
      {time: "09:41", action: "Calcul profil en long", page: "/workflow/etape/profil-en-long"},
      {time: "09:25", action: "Génération MNT", page: "/workflow/etape/topographie"},
      {time: "09:10", action: "Analyse conformité", page: "/workflow/etape/etudes-preliminaires"},
      {time: "08:30", action: "Export note de calcul", page: "/workflow/etape/profil-en-travers"},
      {time: "07:45", action: "Connexion", page: "/login"},
    ],
  },
  {
    id: "u4",
    userId: "4",
    userName: "youssef_technicien",
    userRole: "technicien",
    avatar: "YT",
    isOnline: false,
    lastActive: "Il y a 25 min",
    lastAction: "Import fichier LEV_TOPO.dwg",
    currentPage: "/workflow/etape/topographie",
    sessionStart: "08:00",
    actionsCount: 34,
    recentActions: [
      {time: "09:17", action: "Import fichier DWG", page: "/workflow/etape/topographie"},
      {time: "09:05", action: "Consultation carte", page: "/dashboard/technicien"},
      {time: "08:40", action: "Export points CSV", page: "/workflow/etape/topographie"},
      {time: "08:20", action: "Import données terrain", page: "/projets"},
      {time: "08:00", action: "Connexion", page: "/login"},
    ],
  },
  {
    id: "u5",
    userId: "5",
    userName: "samira_marche",
    userRole: "service_marche",
    avatar: "SM",
    isOnline: false,
    lastActive: "Il y a 1 h",
    lastAction: "Rédaction CCTP",
    currentPage: "/workflow/etape/appel-d-offres",
    sessionStart: "07:30",
    actionsCount: 52,
    recentActions: [
      {time: "08:45", action: "Rédaction CCTP", page: "/workflow/etape/appel-d-offres"},
      {time: "08:30", action: "Consultation AO", page: "/dashboard/service_marche"},
      {time: "08:15", action: "Mise à jour contrat", page: "/workflow/etape/appel-d-offres"},
      {time: "07:45", action: "Export devis", page: "/workflow/etape/estimation-devis"},
      {time: "07:30", action: "Connexion", page: "/login"},
    ],
  },
  {
    id: "u6",
    userId: "6",
    userName: "omar_cdp",
    userRole: "cdp",
    avatar: "OC",
    isOnline: false,
    lastActive: "Il y a 2 h",
    lastAction: "Clôture projet RN13",
    currentPage: "/projets",
    sessionStart: "Hier",
    actionsCount: 28,
    recentActions: [
      {time: "07:30", action: "Clôture projet", page: "/projets"},
      {time: "07:15", action: "Archive documents", page: "/workflow/etape/reception-cloture"},
      {time: "07:00", action: "Export bilan", page: "/workflow/etape/reception-cloture"},
    ],
  },
];

export function ActivityProvider({children}: { children: React.ReactNode }) {
  const [users, setUsers] = useState<UserActivity[]>(demoUsers);
  const [currentUserActivity, setCurrentUserActivity] = useState<UserActivity | null>(null);

  useEffect(() => {
    try {
      const stored = sessionStorage.getItem(STORAGE_KEY);
      if (stored) {
        const parsed = JSON.parse(stored) as UserActivity[];
        setUsers(parsed);
      }
    } catch {
      // ignore
    }
  }, []);

  const persist = useCallback((updated: UserActivity[]) => {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
  }, []);

  const trackAction = useCallback((action: string, page: string) => {
    setUsers((prev) => {
      const updated = prev.map((user) => {
        if (user.isOnline) {
          const newAction = {time: new Date().toLocaleTimeString("fr-FR", {hour: "2-digit", minute: "2-digit"}), action, page};
          return {
            ...user,
            lastActive: "À l'instant",
            lastAction: action,
            currentPage: page,
            actionsCount: user.actionsCount + 1,
            recentActions: [newAction, ...user.recentActions.slice(0, 4)],
          };
        }
        return user;
      });
      persist(updated);
      return updated;
    });
  }, [persist]);

  const updatePresence = useCallback((isOnline: boolean) => {
    setUsers((prev) => {
      const updated = prev.map((user) =>
        isOnline ? {...user, isOnline: true, lastActive: "À l'instant"} : user
      );
      persist(updated);
      return updated;
    });
  }, [persist]);

  return (
    <ActivityContext.Provider value={{users, currentUserActivity, trackAction, updatePresence}}>
      {children}
    </ActivityContext.Provider>
  );
}

export function useActivity() {
  const context = useContext(ActivityContext);
  if (!context) throw new Error("useActivity must be used within ActivityProvider");
  return context;
}
