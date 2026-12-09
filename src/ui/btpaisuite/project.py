"""
Page Projet - Vue générale, documents, données techniques
"""
from __future__ import annotations

import customtkinter as ctk
from tkinter import ttk
import pandas as pd

from src.ui.btpaisuite.theme import *
from src.ui.btpaisuite.widgets.common import StatusBadge


class ProjectPage(ctk.CTkFrame):
    """Page Projet avec sections générales, documents, données"""

    def __init__(self, parent, section: str = "general", on_navigate=None, **kwargs):
        super().__init__(parent, fg_color=BACKGROUND, **kwargs)

        # Layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, 0))
        ctk.CTkLabel(header, text="📁 Projet", font=(FONT_FAMILY, FONT_SIZE_LG, "bold"), text_color=TEXT_PRIMARY).pack(side="left")
        ctk.CTkLabel(header, text="RN12 — PK 12+000 → 18+500", font=(FONT_FAMILY, FONT_SIZE_BASE), text_color=TEXT_MUTED).pack(side="left", padx=SPACING_SM)

        # Sub-navigation
        tabs = ctk.CTkFrame(self, fg_color=SURFACE, corner_radius=RADIUS_MD)
        tabs.grid(row=1, column=0, sticky="ew", padx=SPACING_LG, pady=SPACING_LG)
        for tab in ["Vue générale", "Documents", "Données techniques", "Participants", "Paramètres"]:
            ctk.CTkButton(tabs, text=tab, fg_color="transparent", hover_color=BORDER, text_color=TEXT_SECONDARY, font=(FONT_FAMILY, FONT_SIZE_SM)).pack(side="left", padx=SPACING_XS, pady=SPACING_SM)

        # Content area
        content = ctk.CTkScrollableFrame(self, fg_color=BACKGROUND, corner_radius=0)
        content.grid(row=2, column=0, sticky="nsew", padx=SPACING_LG, pady=(0, SPACING_LG))
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)
        content.grid_rowconfigure(1, weight=0)
        content.grid_rowconfigure(2, weight=0)

        # Informations générales
        info_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        info_frame.grid(row=0, column=0, sticky="nsew", padx=(0, SPACING_SM), pady=(0, SPACING_LG))

        ctk.CTkLabel(info_frame, text="📋 Informations générales", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        fields = [
            ("Nom du projet", "RN12 — Aménagement et renforcement"),
            ("Maître d'ouvrage", "Ministère des Transports"),
            ("Entreprise", "SARL BTP Martin"),
            ("Budget", "2.4M €"),
            ("Durée", "18 mois"),
            ("Périmètre", "PK 12+000 → 18+500"),
            ("Norme", "NF P 98-735 / CCTG"),
            ("Statut", "En cours — Phase profil en travers"),
        ]
        for i, (label, value) in enumerate(fields):
            row = ctk.CTkFrame(info_frame, fg_color="transparent")
            row.pack(fill="x", padx=SPACING_LG, pady=SPACING_XS)
            ctk.CTkLabel(row, text=label, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_MUTED, width=160, anchor="w").pack(side="left")
            val_color = GREEN if value.startswith("En cours") else TEXT_PRIMARY
            ctk.CTkLabel(row, text=value, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=val_color, anchor="w").pack(side="left", fill="x", expand=True)

        # Documents récents
        docs_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        docs_frame.grid(row=0, column=1, sticky="nsew", padx=(SPACING_SM, 0), pady=(0, SPACING_LG))

        ctk.CTkLabel(docs_frame, text="📄 Documents récents", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        docs = [
            ("LEV_TOPO.dwg", "Topographie", "12/05/2026", "2.4 MB"),
            ("Profil_Long.dwg", "Profil", "15/05/2026", "1.8 MB"),
            ("CCTP_RN12.pdf", "CCTP", "10/05/2026", "4.2 MB"),
            ("BPDE_RN12.xlsx", "Estimatif", "18/05/2026", "1.1 MB"),
            ("Geotech_Rapport.pdf", "Géotechnique", "08/05/2026", "3.5 MB"),
        ]
        for doc, type_, date, size in docs:
            row = ctk.CTkFrame(docs_frame, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_MD)
            row.pack(fill="x", padx=SPACING_LG, pady=SPACING_XS)
            ctk.CTkLabel(row, text=f"📄 {doc}", font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_PRIMARY, anchor="w").pack(side="left", fill="x", expand=True, padx=SPACING_MD, pady=SPACING_SM)
            ctk.CTkLabel(row, text=f"{type_} • {date} • {size}", font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED, width=180, anchor="w").pack(side="right", padx=SPACING_MD)

        # Données techniques
        data_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        data_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(0, SPACING_LG))

        ctk.CTkLabel(data_frame, text="📊 Données techniques", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        # Table
        table_header = ctk.CTkFrame(data_frame, fg_color=SURFACE_ELEVATED, corner_radius=0, height=32)
        table_header.pack(fill="x", padx=SPACING_LG, pady=(0, SPACING_SM))
        for col, w in [("Fichier", 260), ("Type", 120), ("Date", 110), ("Taille", 80)]:
            ctk.CTkLabel(table_header, text=col, font=(FONT_FAMILY, FONT_SIZE_SM, "bold"), text_color=TEXT_SECONDARY, width=w, anchor="w").pack(side="left", padx=SPACING_SM)

        files = [
            ("LEV_TOPO.dwg", "Topographie", "12/05/2026", "2.4 MB"),
            ("Profil_Long.dwg", "Profil", "15/05/2026", "1.8 MB"),
            ("CCTP_RN12.pdf", "CCTP", "10/05/2026", "4.2 MB"),
            ("BPDE_RN12.xlsx", "Estimatif", "18/05/2026", "1.1 MB"),
            ("Geotech_Rapport.pdf", "Géotechnique", "08/05/2026", "3.5 MB"),
        ]
        for f, t, d, s in files:
            row = ctk.CTkFrame(data_frame, fg_color="transparent", height=32)
            row.pack(fill="x", padx=SPACING_LG, pady=SPACING_XS)
            ctk.CTkLabel(row, text=f, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_PRIMARY, width=260, anchor="w").pack(side="left", padx=SPACING_SM)
            ctk.CTkLabel(row, text=t, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY, width=120, anchor="w").pack(side="left", padx=SPACING_SM)
            ctk.CTkLabel(row, text=d, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_MUTED, width=110, anchor="w").pack(side="left", padx=SPACING_SM)
            ctk.CTkLabel(row, text=s, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_MUTED, width=80, anchor="w").pack(side="left", padx=SPACING_SM)

        # Participants
        part_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        part_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(0, SPACING_LG))

        ctk.CTkLabel(part_frame, text="👥 Participants", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        participants = [
            ("Ing.", "Chef de projet", "Responsable"),
            ("Ing.", "Topographe", "Topographie"),
            ("Ing.", "Projeteur", "Profil / Travers"),
        ]
        for name, role, team in participants:
            row = ctk.CTkFrame(part_frame, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_MD)
            row.pack(fill="x", padx=SPACING_LG, pady=SPACING_XS)
            ctk.CTkLabel(row, text=f"👤 {name}", font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_PRIMARY, width=180, anchor="w").pack(side="left", padx=SPACING_MD, pady=SPACING_SM)
            ctk.CTkLabel(row, text=role, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY, width=160, anchor="w").pack(side="left", padx=SPACING_SM)
            StatusBadge(row, status="online", text=team).pack(side="left", padx=SPACING_SM)
