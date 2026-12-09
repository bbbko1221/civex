"use client";

import {createContext, useContext, useEffect, useState, useCallback} from "react";

type Theme = "dark" | "light" | "system";
type Language = "fr" | "ar" | "en";
type MapView = "2d" | "3d" | "cesium" | "split";
type DistanceUnit = "m" | "km" | "ft";

interface AppSettings {
  theme: Theme;
  language: Language;
  notifications: boolean;
  emailNotifications: boolean;
  soundNotifications: boolean;
  autoSave: boolean;
  autoSaveInterval: number;
  autoValidation: boolean;
  stepDependencies: boolean;
  parallelExecution: boolean;
  requireAllDocs: boolean;
  notifyOnComplete: boolean;
  strictMode: boolean;
  aiEnabled: boolean;
  aiModel: string;
  confidenceThreshold: number;
  temperature: number;
  enableVision: boolean;
  enableOcr: boolean;
  autoAnalyze: boolean;
  autocad: boolean;
  covadis: boolean;
  revit: boolean;
  excel: boolean;
  openclaw: boolean;
  files: boolean;
  autoReconnect: boolean;
  timeout: number;
  autoBackup: boolean;
  backupInterval: number;
  retentionDays: number;
  compressBackups: boolean;
  exportFormat: string;
  mapDefaultView: MapView;
  showGridLines: boolean;
  showCoordinates: boolean;
  distanceUnit: DistanceUnit;
  rateLimitEnabled: boolean;
  rateLimit: number;
  webhookEnabled: boolean;
  loggingEnabled: boolean;
}

const defaultSettings: AppSettings = {
  theme: "dark",
  language: "fr",
  notifications: true,
  emailNotifications: false,
  soundNotifications: false,
  autoSave: true,
  autoSaveInterval: 5,
  autoValidation: false,
  stepDependencies: true,
  parallelExecution: false,
  requireAllDocs: true,
  notifyOnComplete: true,
  strictMode: false,
  aiEnabled: true,
  aiModel: "gpt-4",
  confidenceThreshold: 85,
  temperature: 0.3,
  enableVision: true,
  enableOcr: true,
  autoAnalyze: true,
  autocad: true,
  covadis: true,
  revit: false,
  excel: true,
  openclaw: true,
  files: true,
  autoReconnect: true,
  timeout: 30,
  autoBackup: true,
  backupInterval: 24,
  retentionDays: 90,
  compressBackups: true,
  exportFormat: "json",
  mapDefaultView: "cesium",
  showGridLines: true,
  showCoordinates: true,
  distanceUnit: "m",
  rateLimitEnabled: true,
  rateLimit: 1000,
  webhookEnabled: false,
  loggingEnabled: true,
};

interface SettingsContextValue {
  settings: AppSettings;
  updateSetting: <K extends keyof AppSettings>(key: K, value: AppSettings[K]) => void;
  resetSettings: () => void;
}

const SettingsContext = createContext<SettingsContextValue | null>(null);

const STORAGE_KEY = "btp_app_settings";

export function SettingsProvider({children}: { children: React.ReactNode }) {
  const [settings, setSettings] = useState<AppSettings>(defaultSettings);

  useEffect(() => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored) {
        const parsed = JSON.parse(stored) as Partial<AppSettings>;
        setSettings((prev) => ({...prev, ...parsed}));
      }
    } catch {
      // ignore parse errors
    }
  }, []);

  const updateSetting = useCallback(<K extends keyof AppSettings>(key: K, value: AppSettings[K]) => {
    setSettings((prev) => {
      const next = {...prev, [key]: value};
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
      return next;
    });
  }, []);

  const resetSettings = useCallback(() => {
    setSettings(defaultSettings);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(defaultSettings));
  }, []);

  return (
    <SettingsContext.Provider value={{settings, updateSetting, resetSettings}}>
      {children}
    </SettingsContext.Provider>
  );
}

export function useSettings() {
  const context = useContext(SettingsContext);
  if (!context) throw new Error("useSettings must be used within SettingsProvider");
  return context;
}
