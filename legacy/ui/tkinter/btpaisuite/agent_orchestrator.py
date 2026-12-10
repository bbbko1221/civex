"""
Page Orchestrateur d'Agents - Vue workflow des agents IA
avec statuts, actions, et connexion OpenRouter optionnelle
"""
from __future__ import annotations

import customtkinter as ctk

from src.ui.btpaisuite.theme import *
from src.ui.btpaisuite.widgets.common import StatusBadge, KPICard
from src.ui.btpaisuite.services import services


class AgentOrchestratorPage(ctk.CTkFrame):
    """Page Orchestrateur IA - Vue par phases du workflow"""

    PHASES = [
        ("Études & Topographie", [
            ("1", "Études préliminaires", "validé"),
            ("2", "Collecte documentaire", "validé"),
            ("3", "Topographie", "validé"),
        ]),
        ("Conception Routière", [
            ("4", "Analyse terrain", "validé"),
            ("5", "Tracé en plan", "validé"),
            ("6", "Profil en long", "validé"),
            ("7", "Profil en travers", "en_cours"),
        ]),
        ("Cubatures & Métrés", [
            ("8", "Terrassements", "en_attente"),
            ("9", "Cubatures", "en_attente"),
            ("10", "Métré", "non_demarre"),
        ]),
        ("Marchés & Exécution", [
            ("11", "Estimation", "non_demarre"),
            ("12", "Pièces techniques", "non_demarre"),
            ("13", "Appel d'offres", "non_demarre"),
            ("14", "Vérifications", "non_demarre"),
            ("15", "Suivi exécution", "non_demarre"),
            ("16", "Réception", "non_demarre"),
            ("17", "Clôture", "non_demarre"),
        ]),
    ]

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=BACKGROUND, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, 0))
        ctk.CTkLabel(header, text="Orchestrateur IA", font=(FONT_FAMILY, FONT_SIZE_LG, "bold"), text_color=TEXT_PRIMARY).pack(side="left")
        mode = "Connecté" if services.is_connected("openrouter") else "Mode Local"
        color = GREEN if services.is_connected("openrouter") else ORANGE
        ctk.CTkLabel(header, text=mode, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=color).pack(side="left", padx=SPACING_SM)

        content = ctk.CTkScrollableFrame(self, fg_color=BACKGROUND, corner_radius=0)
        content.grid(row=1, column=0, sticky="nsew", padx=SPACING_LG, pady=(0, SPACING_LG))
        content.grid_columnconfigure(0, weight=1)

        completed = sum(1 for phase in self.PHASES for step in phase[1] if step[2] == "validé")
        total = sum(len(phase[1]) for phase in self.PHASES)
        progress = completed / total if total else 0

        kpi_row = ctk.CTkFrame(content, fg_color="transparent")
        kpi_row.pack(fill="x", pady=(0, SPACING_LG))
        KPICard(kpi_row, title="Progression", value=f"{completed}/{total}", subtitle=f"{progress*100:.0f}% complétés", color=GREEN, icon="📈").pack(side="left", fill="both", expand=True, padx=(0, SPACING_SM))
        KPICard(kpi_row, title="Mode", value="Local" if not services.is_connected("openrouter") else "Cloud", subtitle="Réponses locales simulées" if not services.is_connected("openrouter") else "Connecté à OpenRouter", color=ACCENT, icon="🛡️").pack(side="left", fill="both", expand=True, padx=SPACING_SM)

        for phase_title, steps in self.PHASES:
            phase_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
            phase_frame.pack(fill="x", pady=(0, SPACING_LG))

            header = ctk.CTkFrame(phase_frame, fg_color="transparent")
            header.pack(fill="x", padx=SPACING_LG, pady=(SPACING_MD, SPACING_SM))
            ctk.CTkLabel(header, text=phase_title, font=(FONT_FAMILY, FONT_SIZE_BASE, "bold"), text_color=TEXT_PRIMARY).pack(side="left")
            phase_completed = sum(1 for s in steps if s[2] == "validé")
            ctk.CTkLabel(header, text=f"{phase_completed}/{len(steps)}", font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED).pack(side="right")

            stepper = ctk.CTkFrame(phase_frame, fg_color="transparent")
            stepper.pack(fill="x", padx=SPACING_MD, pady=(0, SPACING_MD))

            for i, (num, label, status) in enumerate(steps):
                is_last = i == len(steps) - 1
                node = self._build_step_node(stepper, num, label, status)
                node.pack(side="left", expand=True, fill="x")
                if not is_last:
                    connector = ctk.CTkFrame(stepper, width=24, height=2, fg_color=GREEN if status == "validé" else BORDER)
                    connector.pack(side="left", padx=4)

        # Actions rapides
        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.pack(fill="x", pady=(0, SPACING_LG))
        for action in ["▶️ Tout lancer", "⏸️ Suspendre", "🔄 Réinitialiser", "💾 Sauver workflow"]:
            ctk.CTkButton(actions, text=action, fg_color=SURFACE_ELEVATED, hover_color=BORDER, height=32, font=(FONT_FAMILY, FONT_SIZE_SM)).pack(side="left", padx=SPACING_SM)

        # Logs
        logs_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        logs_frame.pack(fill="x", pady=(0, SPACING_LG))
        ctk.CTkLabel(logs_frame, text="Journal d'exécution", font=(FONT_FAMILY, FONT_SIZE_BASE, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_SM))
        self.logs = ctk.CTkTextbox(logs_frame, font=(FONT_FAMILY, FONT_SIZE_XS), fg_color=SURFACE_ELEVATED, border_color=BORDER, border_width=1, height=120)
        self.logs.pack(fill="x", padx=SPACING_MD, pady=(0, SPACING_MD))
        self.logs.insert("1.0", "[Système] Orchestrateur IA initialisé\n[Mode] Local\n[Info] Activez OpenRouter dans Paramètres pour une vraie orchestration\n")
        self.logs.configure(state="disabled")

    def _build_step_node(self, parent, num, label, status):
        frame = ctk.CTkFrame(parent, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
        frame.grid_columnconfigure(0, weight=1)

        colors = {"validé": GREEN, "en_cours": ORANGE, "en_attente": PURPLE, "non_demarre": BORDER}
        color = colors.get(status, BORDER)

        top = ctk.CTkFrame(frame, fg_color=color, corner_radius=RADIUS_SM)
        top.pack(fill="x", padx=4, pady=4)
        ctk.CTkLabel(top, text=num, font=(FONT_FAMILY, FONT_SIZE_XS, "bold"), text_color="white").pack(pady=2)

        ctk.CTkLabel(frame, text=label, font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_SECONDARY, anchor="w", wraplength=100).pack(anchor="w", padx=4, pady=(0, 4))

        return frame
