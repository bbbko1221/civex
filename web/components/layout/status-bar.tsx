"use client";

import {cn} from "@/lib/utils";
import {useI18n} from "@/lib/i18n";

interface StatusBarProps {
  message?: string;
  className?: string;
}

export function StatusBar({message, className}: StatusBarProps) {
  const {t} = useI18n();
  const version = process.env.NEXT_PUBLIC_APP_VERSION ?? "0.2.0";

  return (
    <footer className={cn("flex h-8 items-center justify-between border-t border-border bg-surface px-4 text-xs text-muted-foreground", className)}>
      <span>{message ?? t("status.ready")}</span>
      <span className="tabular">v{version} — {t("app.name")}</span>
    </footer>
  );
}
