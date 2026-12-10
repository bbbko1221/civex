"use client";

import {useProject} from "@/components/providers/project-provider";
import {AlignmentImport} from "@/components/workflow/alignment-import";
import {BpdeCompare} from "@/components/workflow/bpde-compare";

export default function ImportPage() {
  const {currentProject} = useProject();

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <h1 className="text-lg font-semibold">Importer des fichiers</h1>
        <p className="text-xs text-muted-foreground">
          {currentProject ? currentProject.metadata.nom : "Aucun projet sélectionné"} — tracé routier et bordereau des prix
        </p>
      </div>

      <div className="flex-1 overflow-y-auto p-6 scrollbar-thin">
        <div className="mx-auto max-w-4xl space-y-6">
          <AlignmentImport />
          <BpdeCompare />
        </div>
      </div>
    </div>
  );
}
