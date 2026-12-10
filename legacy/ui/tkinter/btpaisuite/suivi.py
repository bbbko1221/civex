"""
Page Suivi - Avancement, planning, risques, coûts, production
"""
from __future__ import annotations

import customtkinter as ctk

from src.ui.btpaisuite.theme import *
from src.ui.btpaisuite.widgets.common import StatusBadge, KPICard


class SuiviPage(ctk.CTkFrame):
    """Page Suivi: avancement, planning, risques, coûts, production"""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=BACKGROUND, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, 0))
        ctk.CTkLabel(header, text="📊 Suivi de projet", font=(FONT_FAMILY, FONT_SIZE_LG, "bold"), text_color=TEXT_PRIMARY).pack(side="left")

        content = ctk.CTkScrollableFrame(self, fg_color=BACKGROUND, corner_radius=0)
        content.grid(row=1, column=0, sticky="nsew", padx=SPACING_LG, pady=(0, SPACING_LG))
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)

        # KPIs
        from src.ui.btpaisuite.widgets.common import KPICard
        kpi_row = ctk.CTkFrame(content, fg_color="transparent")
        kpi_row.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, SPACING_LG))
        KPICard(kpi_row, title="Avancement", value="62%", subtitle="Physique", progress=0.62, color=GREEN, icon="📈").pack(side="left", fill="both", expand=True, padx=(0, SPACING_SM))
        KPICard(kpi_row, title="Budget", value="1.48M €", subtitle="Consommé / 2.4M €", progress=0.62, color=ACCENT, icon="💰").pack(side="left", fill="both", expand=True, padx=SPACING_SM)
        KPICard(kpi_row, title="Risques", value="3", subtitle="Critiques: 1", color=ORANGE, icon="⚠️").pack(side="left", fill="both", expand=True, padx=(SPACING_SM, 0))

        # Planning
        plan_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
        plan_frame.grid(row=1, column=0, sticky="nsew", padx=(0, SPACING_SM), pady=(0, SPACING_LG))
        ctk.CTkLabel(plan_frame, text="📅 Planning", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))
        # Timeline placeholder
        tl = ctk.CTkCanvas(plan_frame, height=200, bg=SURFACE_ELEVATED, highlightthickness=0)
        tl.pack(fill="x", padx=SPACING_LG, pady=(0, SPACING_LG))
        tl.create_text(300, 100, text="Gantt / Timeline\n(Intégration planning)", fill=TEXT_MUTED, font=(FONT_FAMILY, 12))

        # Costs
        cost_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
        cost_frame.grid(row=1, column=1, sticky="nsew", padx=(SPACING_SM, 0), pady=(0, SPACING_LG))
        ctk.CTkLabel(cost_frame, text="💰 Coûts", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        costs = [
            ("Terrassement", "450k €", "67%"),
            ("VRD", "320k €", "45%"),
            ("Ouvrages art.", "280k €", "30%"),
            ("Divers", "80k €", "20%"),
        ]
        for item, montant, pct in costs:
            row = ctk.CTkFrame(cost_frame, fg_color="transparent")
            row.pack(fill="x", padx=SPACING_LG, pady=SPACING_XS)
            ctk.CTkLabel(row, text=item, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_PRIMARY, width=140, anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=montant, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY, width=80, anchor="e").pack(side="left")
            prog = ctk.CTkProgressBar(row, width=120, progress_color=ACCENT)
            prog.set(float(pct.strip("%")) / 100)
            prog.pack(side="left", padx=SPACING_MD)

        # Risks
        risk_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
        risk_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(0, SPACING_LG))
        ctk.CTkLabel(risk_frame, text="⚠️ Risques", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        risks = [
            ("Retard livraison matériaux", "Élevé", "Fournisseur"),
            ("Conditions météo", "Moyen", "Externe"),
            ("Conflit foncier", "Élevé", "Administratif"),
        ]
        for risk, level, source in risks:
            row = ctk.CTkFrame(risk_frame, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_MD)
            row.pack(fill="x", padx=SPACING_LG, pady=SPACING_XS)
            ctk.CTkLabel(row, text=f"⚠️ {risk}", font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_PRIMARY, anchor="w").pack(side="left", fill="x", expand=True, padx=SPACING_MD, pady=SPACING_SM)
            color = RED if level == "Élevé" else ORANGE
            StatusBadge(row, status="online" if level == "Élevé" else "busy", text=level).pack(side="left", padx=SPACING_SM)
            ctk.CTkLabel(row, text=source, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_MUTED, width=120, anchor="w").pack(side="left", padx=SPACING_SM)
