"use client";

import {createContext, useContext, useEffect, useState} from "react";
import type {User} from "@/lib/auth";

interface AuthContextValue {
  user: User | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<User>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({children}: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const stored = sessionStorage.getItem("btp_user");
    if (stored) {
      try {
        setUser(JSON.parse(stored));
      } catch {
        sessionStorage.removeItem("btp_user");
      }
    }
    setIsLoading(false);
  }, []);

  const login = async (email: string, password: string): Promise<User> => {
    await new Promise((resolve) => setTimeout(resolve, 500));

    const normalized = email.toLowerCase();
    const role = normalized.includes("ceo")
      ? "ceo"
      : normalized.includes("cdp")
        ? "cdp"
        : normalized.includes("ingenieur")
          ? "ingenieur"
          : normalized.includes("technicien")
            ? "technicien"
            : normalized.includes("marche") || normalized.includes("marché") || normalized.includes("service")
              ? "service_marche"
              : "technicien";

    const user: User = {
      id: "1",
      email,
      name: email.split("@")[0],
      role,
      avatar: email.substring(0, 2).toUpperCase(),
    };

    setUser(user);
    sessionStorage.setItem("btp_user", JSON.stringify(user));
    return user;
  };

  const logout = () => {
    setUser(null);
    sessionStorage.removeItem("btp_user");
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
