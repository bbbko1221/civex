"use client";

import {useState} from "react";
import {useProject} from "@/components/providers/project-provider";
import {Card, CardContent, CardHeader, CardTitle} from "@/components/ui/card";
import {Badge} from "@/components/ui/badge";
import {Button} from "@/components/ui/button";
import {CreateProjectModal} from "@/components/projects/create-project-modal";
import {FileText, Trash2, AlertTriangle, X} from "lucide-react";
import {Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter} from "@/components/ui/dialog";
import {Input} from "@/components/ui/input";

export default function ProjetsPage() {
  const {projects, currentProject, loadProject, deleteProject} = useProject();
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false);
  const [projectToDelete, setProjectToDelete] = useState<string | null>(null);
  const [deleteCode, setDeleteCode] = useState("");
  const [deleteError, setDeleteError] = useState("");
  const [deleteLoading, setDeleteLoading] = useState(false);

  const handleDeleteRequest = (projectId: string) => {
    setProjectToDelete(projectId);
    setDeleteCode("");
    setDeleteError("");
    setDeleteDialogOpen(true);
  };

  const handleDeleteConfirm = async () => {
    if (!projectToDelete) return;
    setDeleteLoading(true);
    setDeleteError("");
    const success = await deleteProject(projectToDelete, deleteCode);
    if (success) {
      setDeleteDialogOpen(false);
      setProjectToDelete(null);
      setDeleteCode("");
    } else {
      setDeleteError("Code incorrect. Veuillez réessayer.");
    }
    setDeleteLoading(false);
  };

  return (
    <div className="flex h-screen flex-col">
      <div className="border-b border-border bg-surface px-6 py-3">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-lg font-semibold">Mes projets</h1>
            <p className="text-xs text-muted-foreground">Sélectionnez, créez ou supprimez un projet</p>
          </div>
          <CreateProjectModal />
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-6 scrollbar-thin">
        {projects.length === 0 ? (
          <div className="flex h-full flex-col items-center justify-center gap-4 text-center">
            <div className="text-4xl">📁</div>
            <div>
              <h2 className="text-lg font-semibold">Aucun projet</h2>
              <p className="text-sm text-muted-foreground">Créez votre premier projet pour commencer.</p>
            </div>
          </div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {projects.map((project) => (
              <Card
                key={project.metadata.id}
                className={"border-border bg-surface transition-colors hover:border-border/80 " + (currentProject?.metadata.id === project.metadata.id ? "border-primary/60" : "")}
              >
                <CardHeader className="flex flex-row items-start justify-between">
                  <div className="flex items-start gap-3">
                    <div className="flex h-10 w-10 items-center justify-center rounded-md bg-primary/10 text-primary">
                      <FileText className="h-5 w-5"/>
                    </div>
                    <div>
                      <CardTitle className="text-sm">{project.metadata.nom}</CardTitle>
                      <p className="text-xs text-muted-foreground">{project.metadata.reference}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-1">
                    <button
                      type="button"
                      onClick={() => handleDeleteRequest(project.metadata.id)}
                      className="text-muted-foreground hover:text-danger p-1"
                      title="Supprimer"
                    >
                      <Trash2 className="h-4 w-4"/>
                    </button>
                    <Badge variant={project.metadata.statut === "validé" ? "success" : project.metadata.statut === "en_cours" ? "warning" : "default"}>
                      {project.metadata.statut.replace("_", " ")}
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent className="flex items-center justify-between">
                  <div className="text-xs text-muted-foreground">
                    <p>{project.metadata.lieu}</p>
                    <p>Avancement : {project.metadata.avancement}%</p>
                  </div>
                  <Button
                    size="sm"
                    className="h-7 text-xs"
                    onClick={() => loadProject(project.metadata.id)}
                  >
                    {currentProject?.metadata.id === project.metadata.id ? "Actif" : "Ouvrir"}
                  </Button>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>

      <Dialog open={deleteDialogOpen} onOpenChange={setDeleteDialogOpen}>
        <DialogContent className="sm:max-w-md">
          <button
            type="button"
            onClick={() => setDeleteDialogOpen(false)}
            className="absolute right-4 top-4 text-muted-foreground hover:text-foreground"
          >
            <X className="h-4 w-4"/>
          </button>
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <AlertTriangle className="h-5 w-5 text-danger"/>
              Supprimer le projet
            </DialogTitle>
            <DialogDescription>
              Cette action est irréversible. Entrez le code confidentiel pour confirmer la suppression.
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-3 py-4">
            <div className="space-y-2">
              <label className="text-sm font-medium">Code confidentiel</label>
              <Input
                type="password"
                placeholder="Entrez le code..."
                value={deleteCode}
                onChange={(e) => {
                  setDeleteCode(e.target.value);
                  setDeleteError("");
                }}
                className={deleteError ? "border-danger" : ""}
              />
              {deleteError && <p className="text-xs text-danger">{deleteError}</p>}
            </div>
            <p className="text-xs text-muted-foreground">
              Le code par défaut est <strong>1234</strong>.
            </p>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setDeleteDialogOpen(false)} disabled={deleteLoading}>
              Annuler
            </Button>
            <Button variant="danger" onClick={handleDeleteConfirm} disabled={deleteLoading || !deleteCode}>
              {deleteLoading ? "Suppression..." : "Supprimer"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
