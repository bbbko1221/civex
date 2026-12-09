"use client";

import {useState} from "react";
import {cn} from "@/lib/utils";
import {Bot, Send} from "lucide-react";
import {Badge} from "@/components/ui/badge";
import {Button} from "@/components/ui/button";

const mcps = [
  {name: "AutoCAD / Civil 3D MCP", status: "Connecté", variant: "success" as const, color: "#EF4444", initial: "A"},
  {name: "Covadis MCP", status: "Connecté", variant: "success" as const, color: "#10B981", initial: "C"},
  {name: "Revit MCP", status: "Disponible", variant: "warning" as const, color: "#2563EB", initial: "R"},
  {name: "Excel MCP", status: "Connecté", variant: "success" as const, color: "#16A34A", initial: "X"},
  {name: "OpenClaw MCP", status: "Actif", variant: "success" as const, color: "#7C3AED", initial: "O"},
  {name: "Fichiers & OS MCP", status: "Connecté", variant: "success" as const, color: "#64748B", initial: "D"},
];

export function RightPanel() {
  const [message, setMessage] = useState<string | null>(null);

  const handleSendMessage = () => {
    setMessage("Assistant IA : à connecter au backend");
    setTimeout(() => setMessage(null), 3000);
  };

  const handleManageConnectors = () => {
    setMessage("Gestion des connecteurs MCP : à implémenter");
    setTimeout(() => setMessage(null), 3000);
  };

  return (
    <aside className="flex h-screen w-80 flex-col border-l border-border bg-surface">
      <div className="flex flex-1 flex-col overflow-hidden">
        <div className="flex flex-1 flex-col overflow-hidden border-b border-border">
          <div className="flex items-center justify-between border-b border-border px-4 py-3">
            <div className="flex items-center gap-2">
              <Bot className="h-4 w-4"/>
              <span className="text-sm font-semibold">Assistant IA</span>
            </div>
            <Badge variant="success">Connecté</Badge>
          </div>

          <div className="flex-1 overflow-y-auto p-4 scrollbar-thin">
            <div className="space-y-3">
              <div className="flex justify-end">
                <div className="max-w-[85%] rounded-lg bg-primary/10 px-3 py-2 text-sm">
                  Prépare le profil en travers aux PK 12+350 avec largeur de chaussée 7m et talus 3/2.
                </div>
              </div>
              <div className="flex justify-start">
                <div className="max-w-[85%] rounded-lg bg-surface-elevated px-3 py-2 text-sm">
                  <p>Tâche comprise. L&apos;agent &apos;Profil Travers&apos; vient d&apos;être lancé via MCP Civil 3D.</p>
                  <p className="mt-1 text-xs text-muted-foreground">Je vais générer le profil au PK 12+350 avec les paramètres spécifiés.</p>
                </div>
              </div>
              <div className="flex justify-start">
                <div className="max-w-[85%] rounded-lg bg-success/10 px-3 py-2 text-sm">
                  ✅ Tâche terminée avec succès.
                </div>
              </div>
            </div>
          </div>

          <div className="border-t border-border p-3">
            {message && (
              <div className="mb-2 rounded-md border border-warning/30 bg-warning/10 p-2 text-xs text-warning">
                {message}
              </div>
            )}
            <div className="flex items-center gap-2">
              <input
                type="text"
                placeholder="Posez une question ou donnez un ordre..."
                aria-label="Message à l'assistant IA"
                className="flex-1 rounded-md border border-border bg-transparent px-3 py-2 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
              />
              <Button size="icon" className="h-9 w-9 bg-primary hover:bg-primary/90" onClick={handleSendMessage} aria-label="Envoyer">
                <Send className="h-4 w-4"/>
              </Button>
            </div>
          </div>
        </div>

        <div className="flex flex-1 flex-col overflow-hidden">
          <div className="border-b border-border px-4 py-3">
            <span className="text-sm font-semibold">Connecteurs MCP actifs</span>
          </div>

          <div className="flex-1 overflow-y-auto p-3 scrollbar-thin">
            <div className="space-y-2">
              {mcps.map((mcp) => (
                <div key={mcp.name} className="flex items-center gap-3 rounded-lg border border-border bg-surface-elevated p-2.5">
                  <div
                    className="flex h-7 w-7 items-center justify-center rounded-md border border-border text-xs font-bold"
                    style={{color: mcp.color, borderColor: mcp.color + "66"}}
                  >
                    {mcp.initial}
                  </div>
                  <div className="flex-1 truncate text-sm">{mcp.name}</div>
                  <Badge variant={mcp.variant} className="text-[10px]">
                    {mcp.status}
                  </Badge>
                </div>
              ))}
            </div>
          </div>

          <div className="border-t border-border p-3">
            <Button variant="outline" className="w-full text-xs" onClick={handleManageConnectors}>Gérer les connecteurs</Button>
          </div>
        </div>
      </div>
    </aside>
  );
}
