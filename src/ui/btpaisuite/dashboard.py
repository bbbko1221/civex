"""
Page Tableau de bord - Vue principale du projet - Layout Enterprise SaaS
"""
from __future__ import annotations

import customtkinter as ctk

from src.ui.btpaisuite.theme import *
from src.ui.btpaisuite.widgets.common import KPICard, StatusBadge


class MilestoneRow(ctk.CTkFrame):
    """Ligne de jalon avec statut, responsable, date et actions"""

    def __init__(self, parent, name: str, status: str, owner: str, date: str, action_text: str = "", **kwargs):
        super().__init__(parent, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER, **kwargs)

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=0)
        self.grid_columnconfigure(3, weight=0)
        self.grid_columnconfigure(4, weight=0)

        ctk.CTkLabel(self, text=name, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_PRIMARY, anchor="w").grid(row=0, column=0, sticky="w", padx=(SPACING_MD, SPACING_SM), pady=SPACING_SM)
        StatusBadge(self, status=status, text=status.replace("_", " ").title()).grid(row=0, column=1, sticky="w", padx=SPACING_SM)
        ctk.CTkLabel(self, text=owner, font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_SECONDARY).grid(row=0, column=2, sticky="w", padx=SPACING_SM)
        ctk.CTkLabel(self, text=date, font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED).grid(row=0, column=3, sticky="w", padx=SPACING_SM)
        if action_text:
            ctk.CTkButton(self, text=action_text, font=(FONT_FAMILY, FONT_SIZE_XS), fg_color=ACCENT, hover_color=ACCENT_HOVER, width=80, height=24, corner_radius=RADIUS_SM).grid(row=0, column=4, sticky="e", padx=(SPACING_SM, SPACING_MD))


class ActivityRow(ctk.CTkFrame):
    """Ligne d'activité récente avec horodatage et puce d'état"""

    def __init__(self, parent, time: str, text: str, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        ctk.CTkLabel(self, text=time, font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED, width=50).pack(side="left")
        ctk.CTkLabel(self, text="●", font=(FONT_FAMILY, 10), text_color=GREEN, width=16).pack(side="left")
        ctk.CTkLabel(self, text=text, font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_SECONDARY, anchor="w", wraplength=500).pack(side="left", fill="x", expand=True)


class QuickActionCard(ctk.CTkFrame):
    """Carte d'action rapide avec icône et label"""

    COLORS = {
        "import": (GREEN, GREEN_BG),
        "analyse": (ACCENT, ACCENT_MUTED),
        "rapport": (PURPLE, PURPLE_BG),
        "export": (ORANGE, ORANGE_BG),
        "sync": (CYAN, CYAN_BG),
    }

    def __init__(self, parent, key: str, icon: str, title: str, subtitle: str, **kwargs):
        color, bg = self.COLORS.get(key, (ACCENT, ACCENT_MUTED))
        super().__init__(parent, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        ctk.CTkLabel(self, text=icon, font=(FONT_FAMILY, 18)).grid(row=0, column=0, sticky="w", padx=(SPACING_MD, 0), pady=(SPACING_MD, 0))
        ctk.CTkLabel(self, text=title, font=(FONT_FAMILY, FONT_SIZE_BASE, "bold"), text_color=TEXT_PRIMARY, anchor="w", wraplength=140).grid(row=0, column=1, sticky="w", padx=SPACING_SM, pady=(SPACING_MD, 0))
        ctk.CTkLabel(self, text=subtitle, font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED, anchor="w", wraplength=140).grid(row=1, column=0, columnspan=2, sticky="w", padx=SPACING_MD, pady=(SPACING_XS, SPACING_MD))


class DashboardPage(ctk.CTkFrame):
    """Tableau de bord principal du projet"""

    def __init__(self, parent, on_navigate=None, **kwargs):
        super().__init__(parent, fg_color=BACKGROUND, **kwargs)
        self.on_navigate = on_navigate

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1, minsize=280)
        self.grid_rowconfigure(2, weight=0)
        self.grid_rowconfigure(3, weight=0)

        # KPI Row
        kpi_row = ctk.CTkFrame(self, fg_color="transparent")
        kpi_row.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))
        kpi_row.grid_columnconfigure((0,1,2,3,4), weight=1)

        KPICard(kpi_row, title="Avancement global", value="62%", subtitle="Étape 5 • Profil en travers", progress=0.62, color=GREEN, icon="📈", circular=True).grid(row=0, column=0, sticky="nsew", padx=(0, SPACING_SM))
        KPICard(kpi_row, title="Tâches en cours", value="7", subtitle="2 en attente de validation humaine", color=CYAN, icon="⚡").grid(row=0, column=1, sticky="nsew", padx=SPACING_SM)
        KPICard(kpi_row, title="Documents", value="128", subtitle="Fichiers liés au projet", color=PURPLE, icon="📄").grid(row=0, column=2, sticky="nsew", padx=SPACING_SM)
        KPICard(kpi_row, title="Alertes", value="3", subtitle="Actions requises", color=ORANGE, icon="⚠️").grid(row=0, column=3, sticky="nsew", padx=SPACING_SM)
        KPICard(kpi_row, title="Prochain jalon", value="2", subtitle="Validation profil en travers", color=ACCENT, icon="🎯").grid(row=0, column=4, sticky="nsew", padx=(SPACING_SM, 0))

        # Map viewer central
        from src.ui.btpaisuite.map_viewer import MapViewer
        self.viewer = MapViewer(self, project_name="RN12 — Aménagement PK 12+000 → 18+500")
        self.viewer.grid(row=1, column=0, sticky="nsew", padx=SPACING_LG, pady=(0, SPACING_LG))

        # Bottom section: milestones + activities
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.grid(row=2, column=0, sticky="ew", padx=SPACING_LG, pady=(0, SPACING_LG))
        bottom.grid_columnconfigure(0, weight=1)
        bottom.grid_columnconfigure(1, weight=1)

        # Milestones
        milestones = ctk.CTkFrame(bottom, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        milestones.grid(row=0, column=0, sticky="nsew", padx=(0, SPACING_SM))

        header = ctk.CTkFrame(milestones, fg_color="transparent")
        header.pack(fill="x", padx=SPACING_MD, pady=(SPACING_MD, SPACING_SM))
        ctk.CTkLabel(header, text="📋 Jalons & Validation humaine", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(side="left")

        self.milestone_list = ctk.CTkScrollableFrame(milestones, fg_color="transparent", border_width=0)
        self.milestone_list.pack(fill="both", expand=True, padx=SPACING_MD, pady=(0, SPACING_MD))

        jalons = [
            ("Études préliminaires", "validé", "El Morid", "10/05/2026", ""),
            ("Topographie", "validé", "Ach. A.", "12/05/2026", ""),
            ("Tracé en plan", "en_cours", "El Morid", "20/06/2026", "Valider"),
            ("Profil en long", "en_cours", "Mch. M. B.", "—", "Valider"),
            ("Profil en travers", "en_cours", "Mch. M. B.", "—", "Démarrer"),
            ("Cubatures & Métrés", "en_attente", "—", "—", "Démarrer"),
            ("Estimation & Devis", "en_attente", "—", "—", "Démarrer"),
            ("Appel d'offres", "non_demarre", "—", "—", "Démarrer"),
            ("Exécution & Suivi", "non_demarre", "—", "—", ""),
            ("Réception & Clôture", "non_demarre", "—", "—", ""),
        ]
        for name, status, owner, date, action in jalons:
            MilestoneRow(self.milestone_list, name=name, status=status, owner=owner, date=date, action_text=action).pack(fill="x", pady=SPACING_XS)

        # Activities
        activities = ctk.CTkFrame(bottom, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        activities.grid(row=0, column=1, sticky="nsew", padx=(SPACING_SM, 0))

        header2 = ctk.CTkFrame(activities, fg_color="transparent")
        header2.pack(fill="x", padx=SPACING_MD, pady=(SPACING_MD, SPACING_SM))
        ctk.CTkLabel(header2, text="⚡ Activités récentes (Orchestrateur IA)", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(side="left")

        self.activity_list = ctk.CTkScrollableFrame(activities, fg_color="transparent", border_width=0)
        self.activity_list.pack(fill="both", expand=True, padx=SPACING_MD, pady=(0, SPACING_MD))

        activities_data = [
            ("09:42", "L'agent IA a extrait les points topo du fichier 'LEV_TOPO.dwg' via MCP AutoCAD"),
            ("09:39", "Calcul des courbes de niveau terminé (4512 pts)"),
            ("09:31", "Génération du tracé en plan automatique (Variante 1)"),
            ("09:25", "Analyse des contraintes environnementales (IA)"),
            ("09:20", "Importation des données topographiques"),
            ("09:18", "OCR du PDF 'Rapport Géotechnique.pdf' terminé"),
            ("09:15", "Nouvelle tâche lancée par l'utilisateur"),
        ]
        for time, text in activities_data:
            ActivityRow(self.activity_list, time=time, text=text).pack(fill="x", pady=2)

        # Quick actions
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=3, column=0, sticky="ew", padx=SPACING_LG, pady=(0, SPACING_LG))
        actions.grid_columnconfigure((0,1,2,3,4), weight=1)

        QuickActionCard(actions, key="import", icon="📥", title="Importer fichier(s)", subtitle="Plans, RAP, PDF, Excel...").grid(row=0, column=0, sticky="nsew", padx=(0, SPACING_SM))
        QuickActionCard(actions, key="analyse", icon="🧠", title="Lancer analyse IA", subtitle="Audit, Vérifications, Risques").grid(row=0, column=1, sticky="nsew", padx=SPACING_SM)
        QuickActionCard(actions, key="rapport", icon="📊", title="Générer rapport", subtitle="Technique ou administratif").grid(row=0, column=2, sticky="nsew", padx=SPACING_SM)
        QuickActionCard(actions, key="export", icon="📦", title="Exporter livrables", subtitle="Plans, Métré, DOCX, PDF").grid(row=0, column=3, sticky="nsew", padx=SPACING_SM)
        QuickActionCard(actions, key="sync", icon="🔄", title="Synchroniser logiciels", subtitle="Via MCP (OpenClaw)").grid(row=0, column=4, sticky="nsew", padx=(SPACING_SM, 0))
