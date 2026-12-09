"use client";

import {useState} from "react";
import {useProject} from "@/components/providers/project-provider";
import {Button} from "@/components/ui/button";
import {Input} from "@/components/ui/input";
import {Label} from "@/components/ui/label";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
  DialogTrigger,
} from "@/components/ui/dialog";

export function CreateProjectModal() {
  const {createProject} = useProject();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({nom: "", reference: "", maitre_ouvrage: "", lieu: "", code: ""});
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.nom.trim()) return;
    if (form.code !== "1234") {
      setError("Code confidentiel incorrect.");
      return;
    }

    setSaving(true);
    setError("");
    try {
      await createProject({
        nom: form.nom.trim(),
        reference: form.reference.trim(),
        maitre_ouvrage: form.maitre_ouvrage.trim(),
        lieu: form.lieu.trim(),
      });
      setOpen(false);
      setForm({nom: "", reference: "", maitre_ouvrage: "", lieu: "", code: ""});
    } finally {
      setSaving(false);
    }
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="outline" size="sm" className="h-8 text-xs">
          <span className="mr-1">+</span>
          Nouveau projet
        </Button>
      </DialogTrigger>

      <DialogContent className="sm:max-w-md">
        <form onSubmit={handleSubmit}>
          <DialogHeader>
            <DialogTitle>Nouveau projet</DialogTitle>
            <DialogDescription>
              Créez un nouveau projet. Entrez le code confidentiel pour confirmer.
            </DialogDescription>
          </DialogHeader>

          <div className="mt-4 grid gap-4">
            <div className="grid gap-2">
              <Label htmlFor="nom">Nom du projet</Label>
              <Input
                id="nom"
                value={form.nom}
                onChange={(e) => setForm((f) => ({...f, nom: e.target.value}))}
                placeholder="Ex: RN12 - Aménagement PK 12+000 → 18+500"
                required
              />
            </div>

            <div className="grid gap-2">
              <Label htmlFor="reference">Référence</Label>
              <Input
                id="reference"
                value={form.reference}
                onChange={(e) => setForm((f) => ({...f, reference: e.target.value}))}
                placeholder="Ex: RN12-2026"
              />
            </div>

            <div className="grid gap-2">
              <Label htmlFor="maitre_ouvrage">Maître d&apos;ouvrage</Label>
              <Input
                id="maitre_ouvrage"
                value={form.maitre_ouvrage}
                onChange={(e) => setForm((f) => ({...f, maitre_ouvrage: e.target.value}))}
                placeholder="Ex: Ministère de l'Équipement"
              />
            </div>

            <div className="grid gap-2">
              <Label htmlFor="lieu">Lieu</Label>
              <Input
                id="lieu"
                value={form.lieu}
                onChange={(e) => setForm((f) => ({...f, lieu: e.target.value}))}
                placeholder="Ex: Région de Sidi Ifni"
              />
            </div>

            <div className="grid gap-2">
              <Label htmlFor="code">Code confidentiel</Label>
              <Input
                id="code"
                type="password"
                value={form.code}
                onChange={(e) => {
                  setForm((f) => ({...f, code: e.target.value}));
                  setError("");
                }}
                placeholder="Entrez le code..."
                className={error ? "border-danger" : ""}
              />
              {error && <p className="text-xs text-danger">{error}</p>}
              <p className="text-[10px] text-muted-foreground">Code par défaut : 1234</p>
            </div>
          </div>

          <DialogFooter className="mt-6">
            <Button type="button" variant="outline" onClick={() => setOpen(false)} disabled={saving}>
              Annuler
            </Button>
            <Button type="submit" disabled={saving}>
              {saving ? "Création..." : "Créer le projet"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
