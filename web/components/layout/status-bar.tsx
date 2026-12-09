"use client";

import {cn} from "@/lib/utils";

interface StatusBarProps {
  message?: string;
  className?: string;
}

export function StatusBar({message = "✅ Prêt", className}: StatusBarProps) {
  return (
    <footer className={cn("flex h-8 items-center justify-between border-t border-border bg-surface px-4 text-xs text-muted-foreground", className)}>
      <span>{message}</span>
      <span>v1.0.0 — BTP AI Suite</span>
    </footer>
  );
}
