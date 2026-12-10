"use client";

import {useEffect} from "react";
import {useSettings} from "@/lib/settings-context";

export function ThemeApplicator({children}: { children: React.ReactNode }) {
  const {settings} = useSettings();

  useEffect(() => {
    const root = document.documentElement;
    const theme = settings.theme;
    const dark =
      theme === "system"
        ? window.matchMedia("(prefers-color-scheme: dark)").matches
        : theme === "dark";

    root.classList.toggle("dark", dark);
    root.classList.toggle("light", !dark);
    root.dataset.theme = dark ? "dark" : "light";
  }, [settings.theme]);

  // Langue et sens de lecture : l'arabe bascule tout le document en RTL.
  useEffect(() => {
    const root = document.documentElement;
    root.lang = settings.language;
    root.dir = settings.language === "ar" ? "rtl" : "ltr";
  }, [settings.language]);

  return <>{children}</>;
}
