"use client";

import {createContext, useContext, useEffect, useState} from "react";
import type {User, UserRole} from "@/lib/auth";

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

interface AuthContextValue {
  user: User | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<User>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

function toUser(raw: Record<string, unknown>): User {
  const name = String(raw.name ?? raw.email ?? "?");
  return {
    id: String(raw.id ?? ""),
    email: String(raw.email ?? ""),
    name,
    role: raw.role as UserRole,
    avatar: name.slice(0, 2).toUpperCase(),
  };
}

export function AuthProvider({children}: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // La session est portée par un cookie HttpOnly côté serveur : l'état client
  // est toujours dérivé de GET /api/auth/me, jamais d'un stockage navigateur.
  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const response = await fetch(`${API_URL}/api/auth/me`, {credentials: "include"});
        if (!cancelled && response.ok) {
          setUser(toUser(await response.json()));
        }
      } catch {
        // Backend indisponible : aucune session.
      } finally {
        if (!cancelled) setIsLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const login = async (email: string, password: string): Promise<User> => {
    const response = await fetch(`${API_URL}/api/auth/login`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      credentials: "include",
      body: JSON.stringify({email, password}),
    });
    if (!response.ok) {
      throw new Error(
        response.status === 401 ? "Identifiants invalides" : "Connexion impossible",
      );
    }
    const authenticated = toUser(await response.json());
    setUser(authenticated);
    return authenticated;
  };

  const logout = () => {
    void fetch(`${API_URL}/api/auth/logout`, {
      method: "POST",
      credentials: "include",
    }).catch(() => {
      // La déconnexion locale reste valable même si le serveur est injoignable.
    });
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{user, isLoading, login, logout}}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used within AuthProvider");
  return context;
}
