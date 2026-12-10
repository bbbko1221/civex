"use client";

import {useState} from "react";
import {Bot, Send, BookOpen} from "lucide-react";
import {Badge} from "@/components/ui/badge";
import {Button} from "@/components/ui/button";
import {useProject} from "@/components/providers/project-provider";

const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

const mcps = [
  {name: "AutoCAD / Civil 3D MCP", status: "Connecté", variant: "success" as const, color: "#EF4444", initial: "A"},
  {name: "Covadis MCP", status: "Connecté", variant: "success" as const, color: "#10B981", initial: "C"},
  {name: "Revit MCP", status: "Disponible", variant: "warning" as const, color: "#2563EB", initial: "R"},
  {name: "Excel MCP", status: "Connecté", variant: "success" as const, color: "#16A34A", initial: "X"},
  {name: "OpenClaw MCP", status: "Actif", variant: "success" as const, color: "#7C3AED", initial: "O"},
  {name: "Fichiers & OS MCP", status: "Connecté", variant: "success" as const, color: "#64748B", initial: "D"},
];

type Source = {title: string; article: string | null; page: number | null; excerpt: string; score: number};
type Message = {role: "user" | "assistant"; text: string; sources?: Source[]};

export function RightPanel() {
  const {currentProject} = useProject();
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);

  const projectKey = currentProject?.metadata.sourceProjectId ?? currentProject?.metadata.id ?? "";
  const numericProject = /^\d+$/.test(String(projectKey));

  const send = async () => {
    const question = input.trim();
    if (!question || sending) return;
    setInput("");
    setMessages((prev) => [...prev, {role: "user", text: question}]);
    setSending(true);

    try {
      const body: Record<string, unknown> = {question};
      if (numericProject) body.project_id = Number(projectKey);
      const response = await fetch(`${API_URL}/api/rag/ask`, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        credentials: "include",
        body: JSON.stringify(body),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail || "Assistant indisponible");
      setMessages((prev) => [
        ...prev,
        {role: "assistant", text: data.answer, sources: data.sources ?? []},
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {role: "assistant", text: error instanceof Error ? error.message : "Assistant indisponible"},
      ]);
    } finally {
      setSending(false);
    }
  };

  return (
    <aside className="flex h-screen w-80 flex-col border-s border-border bg-surface">
      <div className="flex flex-1 flex-col overflow-hidden">
        <div className="flex flex-1 flex-col overflow-hidden border-b border-border">
          <div className="flex items-center justify-between border-b border-border px-4 py-3">
            <div className="flex items-center gap-2">
              <Bot className="h-4 w-4"/>
              <span className="text-sm font-semibold">Assistant IA</span>
            </div>
            <Badge variant={sending ? "warning" : "success"}>{sending ? "Analyse" : "Connecté"}</Badge>
          </div>

          <div className="flex-1 overflow-y-auto p-4 scrollbar-thin">
            {messages.length === 0 ? (
              <p className="text-sm text-muted-foreground">
                Posez une question sur les documents indexés (CPS du projet, réglementation).
                Les réponses citent leurs sources ; sans clé IA, l&apos;extrait le plus
                pertinent est renvoyé.
              </p>
            ) : (
              <div className="space-y-3">
                {messages.map((message, index) => (
                  <div
                    key={index}
                    data-testid={message.role === "assistant" ? "assistant-message" : "user-message"}
                    className={message.role === "user" ? "flex justify-end" : "flex justify-start"}
                  >
                    <div
                      className={
                        "max-w-[85%] rounded-lg px-3 py-2 text-sm " +
                        (message.role === "user" ? "bg-primary/10" : "bg-surface-elevated")
                      }
                    >
                      <p>{message.text}</p>
                      {message.sources && message.sources.length > 0 && (
                        <ul className="mt-2 space-y-1 border-t border-border/60 pt-2">
                          {message.sources.map((source, sourceIndex) => (
                            <li key={sourceIndex} className="flex items-start gap-1.5 text-[11px] text-muted-foreground">
                              <BookOpen className="mt-0.5 h-3 w-3 shrink-0"/>
                              <span>
                                <span className="text-foreground">{source.title}</span>
                                {source.article ? ` · ${source.article}` : ""}
                                {source.page ? ` · p.${source.page}` : ""}
                              </span>
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="border-t border-border p-3">
            <div className="flex items-center gap-2">
              <input
                type="text"
                value={input}
                onChange={(event) => setInput(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === "Enter") void send();
                }}
                placeholder="Posez une question sur les documents..."
                aria-label="Message à l'assistant IA"
                data-testid="assistant-input"
                className="flex-1 rounded-md border border-border bg-transparent px-3 py-2 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
              />
              <Button
                size="icon"
                className="h-9 w-9 bg-primary hover:bg-primary/90"
                onClick={() => void send()}
                disabled={sending || !input.trim()}
                aria-label="Envoyer"
                data-testid="assistant-send"
              >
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
            <Button variant="outline" className="w-full text-xs" disabled>
              Gérer les connecteurs (bientôt)
            </Button>
          </div>
        </div>
      </div>
    </aside>
  );
}
