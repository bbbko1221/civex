"use client";

import {cn} from "@/lib/utils";
import {Home, GitBranch, CheckCircle, Bot, Settings, ChevronRight, LogOut} from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import {usePathname, useRouter} from "next/navigation";
import {useAuth} from "@/lib/auth-context";
import {hasPageAccess} from "@/lib/rbac";
import type {UserRole} from "@/lib/rbac";

const navItems = [
  {title: "Tableau de bord", href: "/dashboard", icon: Home, category: "PROJET", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {title: "Mes projets", href: "/projets", icon: GitBranch, category: "PROJET", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {title: "Flux de travail", href: "/workflow", icon: GitBranch, category: "FLUX DE TRAVAIL (A → Z)", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {title: "Validation & Jalons", href: "/validation", icon: CheckCircle, category: "FLUX DE TRAVAIL (A → Z)", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {title: "Orchestrateur", href: "/orchestrateur", icon: Bot, category: "IA & AUTOMATISATION", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {title: "Paramètres", href: "/parametres", icon: Settings, category: "PARAMÈTRES", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
];

const workflowSteps = [
  {num: "1", label: "Études préliminaires", slug: "etudes-preliminaires"},
  {num: "2", label: "Topographie", slug: "topographie"},
  {num: "3", label: "Tracé en plan", slug: "trace-en-plan"},
  {num: "4", label: "Profil en long", slug: "profil-en-long"},
  {num: "5", label: "Profil en travers", slug: "profil-en-travers"},
  {num: "6", label: "Cubatures & Métrés", slug: "cubatures-metres"},
  {num: "7", label: "Estimation & Devis", slug: "estimation-devis"},
  {num: "8", label: "Appel d'offres", slug: "appel-d-offres"},
  {num: "9", label: "Exécution & Suivi", slug: "execution-suivi"},
  {num: "10", label: "Réception & Clôture", slug: "reception-cloture"},
];

const categories = ["PROJET", "FLUX DE TRAVAIL (A → Z)", "IA & AUTOMATISATION", "PARAMÈTRES"];

export function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const {user, logout} = useAuth();
  const userRole = (user?.role ?? "cdp") as UserRole;

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  const filteredNav = (cat: string) => navItems.filter((item) => item.category === cat && item.roles.includes(userRole));

  return (
    <aside className="flex h-screen w-60 flex-col border-r border-border bg-surface">
      <div className="flex items-center justify-center px-2 pt-5 pb-2">
        <div className="relative h-24 w-full max-w-[160px]">
          <Image
            src="/logos/logo_wbg.png"
            alt="BTP AI Suite"
            fill
            unoptimized
            className="object-contain"
            sizes="160px"
          />
        </div>
      </div>

      <nav className="flex-1 overflow-y-auto px-2 py-2 scrollbar-thin">
        {categories.map((cat) => {
          const items = filteredNav(cat);

          if (cat === "FLUX DE TRAVAIL (A → Z)") {
            const canAccessWorkflow = hasPageAccess(userRole, "workflow");
            if (!canAccessWorkflow) return null;

            return (
              <div key={cat} className="mt-4 mb-1">
                <p className="px-3 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">{cat}</p>
                <div className="mt-1 space-y-1">
                  {workflowSteps.map((step) => {
                    const isActive = pathname === `/workflow/etape/${step.slug}`;
                    return (
                      <Link
                        key={step.num}
                        href={`/workflow/etape/${step.slug}`}
                        className={"flex w-full items-center gap-2 rounded-md px-3 py-1.5 text-left text-xs transition-colors " + (isActive ? "bg-border text-foreground" : "text-muted-foreground hover:bg-surface-elevated hover:text-foreground")}
                      >
                        <span className="flex h-5 w-5 items-center justify-center rounded-full border border-border text-[10px] font-bold text-muted-foreground">
                          {step.num}
                        </span>
                        <span className="truncate">{step.label}</span>
                      </Link>
                    );
                  })}
                </div>
              </div>
            );
          }

          if (items.length === 0) return null;

          return (
            <div key={cat} className="mt-4 mb-1">
              <p className="px-3 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">{cat}</p>
              <div className="mt-1 space-y-1">
                {items.map((item) => {
                  const isActive = pathname === item.href || (item.href !== "/" && pathname.startsWith(item.href));
                  const Icon = item.icon;
                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      className={cn(
                        "flex items-center gap-2 rounded-md px-3 py-2 text-sm transition-colors",
                        isActive ? "bg-border text-foreground" : "text-muted-foreground hover:bg-surface-elevated hover:text-foreground"
                      )}
                    >
                      <Icon className="h-4 w-4"/>
                      <span className="flex-1 truncate">{item.title}</span>
                      {isActive && <ChevronRight className="h-4 w-4 text-muted-foreground"/>}
                    </Link>
                  );
                })}
              </div>
            </div>
          );
        })}
      </nav>

      <div className="border-t border-border px-4 py-3">
        <div className="flex items-center gap-2">
          <div className="h-2 w-2 rounded-full bg-success"/>
          <span className="text-xs font-medium text-muted-foreground">{user?.name ?? "Utilisateur"}</span>
          <button
            onClick={handleLogout}
            className="ml-auto flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground"
            title="Déconnexion"
            aria-label="Déconnexion"
          >
            <LogOut className="h-3.5 w-3.5"/>
          </button>
        </div>
      </div>
    </aside>
  );
}
