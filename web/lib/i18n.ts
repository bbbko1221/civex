"use client";

import {useSettings} from "@/lib/settings-context";

export type Lang = "fr" | "ar" | "en";

type Dict = Record<string, string>;

const fr: Dict = {
  "app.name": "CIVEX",
  "nav.category.project": "PROJET",
  "nav.category.workflow": "FLUX DE TRAVAIL (A → Z)",
  "nav.category.ai": "IA & AUTOMATISATION",
  "nav.category.settings": "PARAMÈTRES",
  "nav.dashboard": "Tableau de bord",
  "nav.projects": "Mes projets",
  "nav.import": "Importer",
  "nav.cps": "Générer un CPS",
  "nav.workflow": "Flux de travail",
  "nav.validation": "Validation & Jalons",
  "nav.cner": "Ressources CNER",
  "nav.orchestrator": "Orchestrateur",
  "nav.settings": "Paramètres",
  "step.1": "Études préliminaires",
  "step.2": "Topographie",
  "step.3": "Tracé en plan",
  "step.4": "Profil en long",
  "step.5": "Profil en travers",
  "step.6": "Cubatures & Métrés",
  "step.7": "Estimation & Devis",
  "step.8": "Appel d'offres",
  "step.9": "Exécution & Suivi",
  "step.10": "Réception & Clôture",
  "status.ready": "Prêt",
  "common.logout": "Déconnexion",
  "common.noProject": "Aucun projet",
  "common.search": "Rechercher...",
  "common.language": "Langue",
  "common.theme": "Thème",
  "header.openclaw": "OpenClaw",
  "header.openclawHint": "OpenClaw : connexion à configurer dans les Paramètres.",
};

const ar: Dict = {
  "app.name": "CIVEX",
  "nav.category.project": "المشروع",
  "nav.category.workflow": "سير العمل (أ → ي)",
  "nav.category.ai": "الذكاء الاصطناعي والأتمتة",
  "nav.category.settings": "الإعدادات",
  "nav.dashboard": "لوحة القيادة",
  "nav.projects": "مشاريعي",
  "nav.import": "استيراد",
  "nav.cps": "إنشاء CPS",
  "nav.workflow": "سير العمل",
  "nav.validation": "التحقق والمعالم",
  "nav.cner": "موارد CNER",
  "nav.orchestrator": "المنسق",
  "nav.settings": "الإعدادات",
  "step.1": "الدراسات الأولية",
  "step.2": "الطبوغرافيا",
  "step.3": "التخطيط الأفقي",
  "step.4": "المظهر الطولي",
  "step.5": "المقطع العرضي",
  "step.6": "الحفريات والكميات",
  "step.7": "التقدير والعرض",
  "step.8": "طلب العروض",
  "step.9": "التنفيذ والمتابعة",
  "step.10": "الاستلام والإغلاق",
  "status.ready": "جاهز",
  "common.logout": "تسجيل الخروج",
  "common.noProject": "لا يوجد مشروع",
  "common.search": "بحث...",
  "common.language": "اللغة",
  "common.theme": "المظهر",
  "header.openclaw": "OpenClaw",
  "header.openclawHint": "OpenClaw: يجب ضبط الاتصال في الإعدادات.",
};

const en: Dict = {
  "app.name": "CIVEX",
  "nav.category.project": "PROJECT",
  "nav.category.workflow": "WORKFLOW (A → Z)",
  "nav.category.ai": "AI & AUTOMATION",
  "nav.category.settings": "SETTINGS",
  "nav.dashboard": "Dashboard",
  "nav.projects": "My projects",
  "nav.import": "Import",
  "nav.cps": "Generate CPS",
  "nav.workflow": "Workflow",
  "nav.validation": "Validation & Milestones",
  "nav.cner": "CNER resources",
  "nav.orchestrator": "Orchestrator",
  "nav.settings": "Settings",
  "step.1": "Preliminary studies",
  "step.2": "Topography",
  "step.3": "Plan alignment",
  "step.4": "Longitudinal profile",
  "step.5": "Cross-section",
  "step.6": "Earthworks & Quantities",
  "step.7": "Estimate & Quote",
  "step.8": "Tender",
  "step.9": "Execution & Monitoring",
  "step.10": "Handover & Closure",
  "status.ready": "Ready",
  "common.logout": "Logout",
  "common.noProject": "No project",
  "common.search": "Search...",
  "common.language": "Language",
  "common.theme": "Theme",
  "header.openclaw": "OpenClaw",
  "header.openclawHint": "OpenClaw: connection to configure in Settings.",
};

const dicts: Record<Lang, Dict> = {fr, ar, en};

export function useI18n() {
  const {settings} = useSettings();
  const lang = (["fr", "ar", "en"].includes(settings.language) ? settings.language : "fr") as Lang;
  const dict = dicts[lang];
  const t = (key: string) => dict[key] ?? fr[key] ?? key;
  const dir = lang === "ar" ? "rtl" : "ltr";
  return {lang, dir, t};
}
