"use client";

import {useEffect, useState} from "react";
import {Bell, AlertTriangle} from "lucide-react";
import {useProject} from "@/components/providers/project-provider";

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

type Alert = {
  id: number;
  step: string;
  requirement: string;
  reason: string;
  severity: string;
  status: string;
};

export function NotificationsBell() {
  const {currentProject} = useProject();
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [open, setOpen] = useState(false);

  const projectKey =
    currentProject?.metadata.sourceProjectId ?? currentProject?.metadata.id ?? "";
  const numericProject = /^\d+$/.test(String(projectKey));

  useEffect(() => {
    setAlerts([]);
    if (!numericProject) return;
    let cancelled = false;
    fetch(`${API_URL}/api/projects/${projectKey}/notifications`, {credentials: "include"})
      .then((response) => (response.ok ? response.json() : []))
      .then((data) => {
        if (!cancelled && Array.isArray(data)) setAlerts(data as Alert[]);
      })
      .catch(() => {
        // Backend indisponible : la cloche reste silencieuse.
      });
    return () => {
      cancelled = true;
    };
  }, [projectKey, numericProject]);

  return (
    <div className="relative">
      <button
        type="button"
        data-testid="notifications-bell"
        aria-label="Notifications"
        aria-expanded={open}
        className="relative flex h-8 w-8 items-center justify-center rounded-md text-muted-foreground transition-colors hover:bg-surface-elevated hover:text-foreground"
        onClick={() => setOpen((prev) => !prev)}
      >
        <Bell className="h-4 w-4"/>
        {alerts.length > 0 && (
          <span
            data-testid="notifications-count"
            className="absolute -end-1 -top-1 flex h-4 min-w-4 items-center justify-center rounded-full bg-danger px-1 text-[10px] font-semibold text-white"
          >
            {alerts.length}
          </span>
        )}
      </button>

      {open && (
        <div
          data-testid="notifications-panel"
          role="status"
          className="absolute end-0 top-full z-50 mt-1 w-80 rounded-md border border-border bg-surface-elevated p-2 shadow-lg"
        >
          <p className="px-2 pb-1 text-xs font-semibold">Éléments manquants</p>
          {alerts.length === 0 ? (
            <p className="px-2 py-2 text-xs text-muted-foreground">Aucune alerte ouverte.</p>
          ) : (
            <ul className="max-h-72 space-y-1 overflow-y-auto">
              {alerts.map((alert) => (
                <li
                  key={alert.id}
                  data-testid="notification-item"
                  className="flex items-start gap-2 rounded-md px-2 py-1.5 text-xs"
                >
                  <AlertTriangle
                    className={
                      alert.severity === "blocking" ? "mt-0.5 h-3.5 w-3.5 text-danger" : "mt-0.5 h-3.5 w-3.5 text-warning"
                    }
                  />
                  <span className="flex-1">
                    <span className="block text-foreground">{alert.reason}</span>
                    <span className="block text-[10px] text-muted-foreground">{alert.step}</span>
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
