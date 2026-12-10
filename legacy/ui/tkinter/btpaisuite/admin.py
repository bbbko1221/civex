"""
Page Administration - Utilisateurs, rôles, paramètres, logs
"""
from __future__ import annotations

import customtkinter as ctk

from src.ui.btpaisuite.theme import *
from src.ui.btpaisuite.widgets.common import StatusBadge


class AdminPage(ctk.CTkFrame):
    """Page Administration"""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=BACKGROUND, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, 0))
        ctk.CTkLabel(header, text="⚙️ Administration", font=(FONT_FAMILY, FONT_SIZE_LG, "bold"), text_color=TEXT_PRIMARY).pack(side="left")

        content = ctk.CTkScrollableFrame(self, fg_color=BACKGROUND, corner_radius=0)
        content.grid(row=1, column=0, sticky="nsew", padx=SPACING_LG, pady=(0, SPACING_LG))
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)

        # Users
        users_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
        users_frame.grid(row=0, column=0, sticky="nsew", padx=(0, SPACING_SM), pady=(0, SPACING_LG))

        ctk.CTkLabel(users_frame, text="👥 Utilisateurs", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        users = [
            ("Ing.", "Chef de projet", "Admin", "En ligne"),
            ("Ing.", "Topographe", "Éditeur", "En ligne"),
            ("Ing.", "Projeteur", "Éditeur", "En ligne"),
        ]
        for name, role, perm, status in users:
            row = ctk.CTkFrame(users_frame, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_MD)
            row.pack(fill="x", padx=SPACING_LG, pady=SPACING_XS)
            ctk.CTkLabel(row, text=f"👤 {name}", font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_PRIMARY, anchor="w").pack(side="left", fill="x", expand=True, padx=SPACING_MD, pady=SPACING_SM)
            ctk.CTkLabel(row, text=role, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY, width=120, anchor="w").pack(side="left")
            ctk.CTkLabel(row, text=perm, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_MUTED, width=80, anchor="w").pack(side="left")
            StatusBadge(row, status="online", text=status).pack(side="left", padx=SPACING_SM)

        # Logs
        logs_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
        logs_frame.grid(row=0, column=1, sticky="nsew", padx=(SPACING_SM, 0), pady=(0, SPACING_LG))

        ctk.CTkLabel(logs_frame, text="📋 Logs système", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        logs = ctk.CTkTextbox(logs_frame, font=(FONT_FAMILY, FONT_SIZE_XS), fg_color=SURFACE_ELEVATED, border_color=BORDER, border_width=1, height=300)
        logs.pack(fill="both", expand=True, padx=SPACING_MD, pady=(0, SPACING_MD))
        logs.insert("1.0", "[10:42] INFO  - Agent Topographie: Lecture LEV_TOPO.dwg\n"
                           "[10:43] INFO  - MCP Civil 3D: Extraction 4512 points\n"
                           "[10:45] INFO  - Agent Tracé: Génération variante 01\n"
                           "[10:47] INFO  - Agent Contrôle: Vérification rayons OK\n"
                           "[10:48] INFO  - Human Validation: Variante approuvée\n"
                           "[10:50] INFO  - MCP Covadis: Import topo OK\n"
                           "[11:02] WARN  - Pente PK 14+350 dépasse 6%\n"
                           "[11:15] INFO  - Agent Métré: Calcul en cours...\n")
        logs.configure(state="disabled")

        # Parameters
        params_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
        params_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(0, SPACING_LG))

        ctk.CTkLabel(params_frame, text="🔧 Paramètres système", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        params = [
            ("OpenRouter API Key", "••••••••", "configuré"),
            ("Modèle IA par défaut", "Claude 3.5 Sonnet", "configuré"),
            ("Tesseract OCR", "C:\\Program Files\\Tesseract...", "configuré"),
            ("AutoCAD MCP", "localhost:8180", "connecté"),
            ("Revit MCP", "localhost:5000", "disponible"),
            ("Excel MCP", "npx @negokaz/excel-mcp-server", "installé"),
        ]
        for param, value, status in params:
            row = ctk.CTkFrame(params_frame, fg_color="transparent")
            row.pack(fill="x", padx=SPACING_LG, pady=SPACING_XS)
            ctk.CTkLabel(row, text=param, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_PRIMARY, width=200, anchor="w").pack(side="left")
            ctk.CTkEntry(row, font=(FONT_FAMILY, FONT_SIZE_SM), width=280).pack(side="left", padx=SPACING_MD)
            StatusBadge(row, status="online" if status == "connecté" or status == "configuré" else "busy", text=status).pack(side="left", padx=SPACING_SM)
