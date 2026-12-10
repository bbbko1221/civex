"use client";

import {cn} from "@/lib/utils";
import {Home, GitBranch, CheckCircle, Bot, Settings, ChevronRight, LogOut, Database, Upload, FileText} from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import {usePathname, useRouter} from "next/navigation";
import {useAuth} from "@/lib/auth-context";
import {hasPageAccess} from "@/lib/rbac";
import type {UserRole} from "@/lib/rbac";
import {useI18n} from "@/lib/i18n";

const navItems = [
  {titleKey: "nav.dashboard", href: "/dashboard", icon: Home, categoryKey: "nav.category.project", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {titleKey: "nav.projects", href: "/projets", icon: GitBranch, categoryKey: "nav.category.project", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {titleKey: "nav.import", href: "/import", icon: Upload, categoryKey: "nav.category.project", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {titleKey: "nav.cps", href: "/cps", icon: FileText, categoryKey: "nav.category.project", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {titleKey: "nav.workflow", href: "/workflow", icon: GitBranch, categoryKey: "nav.category.workflow", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {titleKey: "nav.validation", href: "/validation", icon: CheckCircle, categoryKey: "nav.category.workflow", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {titleKey: "nav.cner", href: "/cner", icon: Database, categoryKey: "nav.category.project", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {titleKey: "nav.orchestrator", href: "/orchestrateur", icon: Bot, categoryKey: "nav.category.ai", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
  {titleKey: "nav.settings", href: "/parametres", icon: Settings, categoryKey: "nav.category.settings", roles: ["ceo", "cdp", "ingenieur", "technicien", "service_marche"]},
];

const workflowSteps = [
  {num: "1", labelKey: "step.1", slug: "etudes-preliminaires"},
  {num: "2", labelKey: "step.2", slug: "topographie"},
  {num: "3", labelKey: "step.3", slug: "trace-en-plan"},
  {num: "4", labelKey: "step.4", slug: "profil-en-long"},
  {num: "5", labelKey: "step.5", slug: "profil-en-travers"},
  {num: "6", labelKey: "step.6", slug: "cubatures-metres"},
  {num: "7", labelKey: "step.7", slug: "estimation-devis"},
  {num: "8", labelKey: "step.8", slug: "appel-d-offres"},
  {num: "9", labelKey: "step.9", slug: "execution-suivi"},
  {num: "10", labelKey: "step.10", slug: "reception-cloture"},
];

const categoryKeys = [
  "nav.category.project",
  "nav.category.workflow",
  "nav.category.ai",
  "nav.category.settings",
];

export function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const {user, logout} = useAuth();
  const {t} = useI18n();
  const userRole = (user?.role ?? "cdp") as UserRole;

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  const filteredNav = (categoryKey: string) =>
    navItems.filter((item) => item.categoryKey === categoryKey && item.roles.includes(userRole));

  return (
    <aside className="flex h-screen w-60 flex-col border-e border-border bg-surface">
      <div className="flex items-center justify-center px-2 pt-5 pb-2">
        <div className="relative h-24 w-full max-w-[160px]">
          <Image
            src="/logos/logo_wbg.png"
            alt={t("app.name")}
            fill
            unoptimized
            className="object-contain"
            sizes="160px"
          />
        </div>
      </div>

      <nav className="flex-1 overflow-y-auto px-2 py-2 scrollbar-thin">
        {categoryKeys.map((categoryKey) => {
          const items = filteredNav(categoryKey);

          if (categoryKey === "nav.category.workflow") {
            const canAccessWorkflow = hasPageAccess(userRole, "workflow");
            if (!canAccessWorkflow) return null;

            return (
              <div key={categoryKey} className="mt-4 mb-1">
                <p className="px-3 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">{t(categoryKey)}</p>
                <div className="mt-1 space-y-1">
                  {workflowSteps.map((step) => {
                    const isActive = pathname === `/workflow/etape/${step.slug}`;
                    return (
                      <Link
                        key={step.num}
                        href={`/workflow/etape/${step.slug}`}
                        className={cn(
                          "flex w-full items-center gap-2 rounded-md px-3 py-1.5 text-start text-xs transition-colors",
                          isActive ? "bg-border text-foreground" : "text-muted-foreground hover:bg-surface-elevated hover:text-foreground",
                        )}
                      >
                        <span className="flex h-5 w-5 items-center justify-center rounded-full border border-border text-[10px] font-bold text-muted-foreground">
                          {step.num}
                        </span>
                        <span className="truncate">{t(step.labelKey)}</span>
                      </Link>
                    );
                  })}
                </div>
              </div>
            );
          }

          if (items.length === 0) return null;

          return (
            <div key={categoryKey} className="mt-4 mb-1">
              <p className="px-3 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">{t(categoryKey)}</p>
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
                        isActive ? "bg-border text-foreground" : "text-muted-foreground hover:bg-surface-elevated hover:text-foreground",
                      )}
                    >
                      <Icon className="h-4 w-4"/>
                      <span className="flex-1 truncate">{t(item.titleKey)}</span>
                      {isActive && <ChevronRight className="h-4 w-4 text-muted-foreground rtl:rotate-180"/>}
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
            className="ms-auto flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground"
            title={t("common.logout")}
            aria-label={t("common.logout")}
          >
            <LogOut className="h-3.5 w-3.5"/>
          </button>
        </div>
      </div>
    </aside>
  );
}
