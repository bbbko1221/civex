"use client";

import {CpsGenerator} from "@/components/workflow/cps-generator";

export default function CpsPage() {
  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <h1 className="text-lg font-semibold">Cahier des Prescriptions Spéciales</h1>
        <p className="text-xs text-muted-foreground">
          Génération locale simulée d&apos;un CPS marocain, avec aperçu immédiat
        </p>
      </div>

      <div className="flex-1 overflow-y-auto p-6 scrollbar-thin">
        <div className="mx-auto max-w-4xl">
          <CpsGenerator />
        </div>
      </div>
    </div>
  );
}
