"""
Page Métres - Cubatures, quantités, métrés, DQE
"""
from __future__ import annotations

import customtkinter as ctk

from src.ui.btpaisuite.theme import *
from src.ui.btpaisuite.widgets.common import KPICard, StatusBadge


class MetresPage(ctk.CTkFrame):
    """Page Métres: cubatures, quantités, DQE"""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=BACKGROUND, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, 0))
        ctk.CTkLabel(header, text="📏 Métres & Cubatures", font=(FONT_FAMILY, FONT_SIZE_LG, "bold"), text_color=TEXT_PRIMARY).pack(side="left")

        content = ctk.CTkScrollableFrame(self, fg_color=BACKGROUND, corner_radius=0)
        content.grid(row=1, column=0, sticky="nsew", padx=SPACING_LG, pady=(0, SPACING_LG))
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)

        kpi_row = ctk.CTkFrame(content, fg_color="transparent")
        kpi_row.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, SPACING_LG))
        KPICard(kpi_row, title="Volume terrassement", value="12450 m³", subtitle="Déblai / remblai", progress=0.55, color=ACCENT, icon="⛰️").pack(side="left", fill="both", expand=True, padx=(0, SPACING_SM))
        KPICard(kpi_row, title="VRD", value="8.2 km", subtitle="Réseaux divers", progress=0.35, color=PURPLE, icon="🔗").pack(side="left", fill="both", expand=True, padx=SPACING_SM)
        KPICard(kpi_row, title="DQE", value="2.4M €", subtitle="Détail quantitatif estimatif", progress=0.42, color=GREEN, icon="🧮").pack(side="left", fill="both", expand=True, padx=(SPACING_SM, 0))

        tables = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
        tables.grid(row=1, column=0, sticky="nsew", padx=(0, SPACING_SM), pady=(0, SPACING_LG))
        ctk.CTkLabel(tables, text="📊 Tableau quantitatif", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        rows = [
            ("Terrassement général", "12450 m³", "156000 €", "validé"),
            ("Assise de chaussée", "4200 m³", "84000 €", "en_cours"),
            ("Béton hydraulique", "1800 m³", "126000 €", "en_attente"),
            ("Acier HA", "45 t", "27000 €", "non_demarre"),
        ]
        table_header = ctk.CTkFrame(tables, fg_color=SURFACE_ELEVATED, corner_radius=0, height=32)
        table_header.pack(fill="x", padx=SPACING_LG, pady=(0, SPACING_SM))
        for col, w in [("Poste", 220), ("Quantité", 120), ("Montant", 120), ("Statut", 120)]:
            ctk.CTkLabel(table_header, text=col, font=(FONT_FAMILY, FONT_SIZE_SM, "bold"), text_color=TEXT_SECONDARY, width=w, anchor="w").pack(side="left", padx=SPACING_SM)

        status_colors = {
            "validé": (GREEN, GREEN_BG),
            "en_cours": (ACCENT, ACCENT_MUTED),
            "en_attente": (ORANGE, ORANGE_BG),
            "non_demarre": (TEXT_MUTED, SURFACE_ELEVATED),
        }
        for poste, qte, montant, statut in rows:
            row = ctk.CTkFrame(tables, fg_color="transparent", height=36)
            row.pack(fill="x", padx=SPACING_LG, pady=SPACING_XS)
            ctk.CTkLabel(row, text=poste, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_PRIMARY, width=220, anchor="w").pack(side="left", padx=SPACING_SM)
            ctk.CTkLabel(row, text=qte, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY, width=120, anchor="e").pack(side="left", padx=SPACING_SM)
            ctk.CTkLabel(row, text=montant, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY, width=120, anchor="e").pack(side="left", padx=SPACING_SM)
            StatusBadge(row, status=statut if statut in ["online", "busy", "offline", "error"] else "default", text=statut.replace("_", " ").title()).pack(side="left", padx=SPACING_SM)

        import_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
        import_frame.grid(row=1, column=1, sticky="nsew", padx=(SPACING_SM, 0), pady=(0, SPACING_LG))
        ctk.CTkLabel(import_frame, text="📥 Import / Export", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        for label, icon in [("Importer métré Excel", "📊"), ("Exporter DQE PDF", "📄"), ("Envoyer vers Covadis", "🗺️")]:
            ctk.CTkButton(import_frame, text=f"{icon} {label}", fg_color=SURFACE_ELEVATED, hover_color=BORDER, height=40, anchor="w", font=(FONT_FAMILY, FONT_SIZE_BASE)).pack(fill="x", padx=SPACING_LG, pady=SPACING_SM)

        analysis = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
        analysis.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(0, SPACING_LG))
        ctk.CTkLabel(analysis, text="📈 Analyse comparative", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))
        ctk.CTkLabel(analysis, text="Comparaison BPDE vs Offre en cours...", font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY).pack(anchor="w", padx=SPACING_LG, pady=(0, SPACING_LG))