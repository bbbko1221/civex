"use client";

import {useEffect} from "react";
import {useSettings} from "@/lib/settings-context";

export function ThemeApplicator({children}: { children: React.ReactNode }) {
  const {settings} = useSettings();

  useEffect(() => {
    const root = document.documentElement;
    const theme = settings.theme;

    if (theme === "system") {
      const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
      root.classList.toggle("dark", prefersDark);
      root.classList.toggle("light", !prefersDark);
    } else if (theme === "dark") {
      root.classList.add("dark");
      root.classList.remove("light");
    } else {
      root.classList.add("light");
      root.classList.remove("dark");
    }
  }, [settings.theme]);

  return <>{children}</>;
}
