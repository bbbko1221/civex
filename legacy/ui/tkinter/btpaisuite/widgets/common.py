"""
Widgets réutilisables BTP AI Suite - Style Enterprise SaaS
"""
from __future__ import annotations

import math
import customtkinter as ctk
from typing import Optional

from src.ui.btpaisuite.theme import *


class KPICard(ctk.CTkFrame):
    """Carte KPI dashboard avec icône, valeur, label et optionnellement une jauge circulaire"""

    def __init__(self, parent, title: str, value: str, subtitle: str = "", progress: float | None = None, color: str = ACCENT, icon: str = "", circular: bool = False, **kwargs):
        super().__init__(parent, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER, **kwargs)

        if circular and progress is not None:
            self._build_circular(parent, title, value, subtitle, progress, color, icon, **kwargs)
            return

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=SPACING_MD, pady=(SPACING_MD, 0))

        if icon:
            ctk.CTkLabel(header, text=icon, font=(FONT_FAMILY, 16)).pack(side="left")

        ctk.CTkLabel(header, text=title, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY, wraplength=200).pack(side="left", padx=(SPACING_SM, 0), fill="x", expand=True)

        ctk.CTkLabel(self, text=value, font=(FONT_FAMILY, FONT_SIZE_XL, "bold"), text_color=color, wraplength=200).pack(anchor="w", padx=SPACING_MD)

        if subtitle:
            ctk.CTkLabel(self, text=subtitle, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_MUTED, wraplength=200).pack(anchor="w", padx=SPACING_MD)

        if progress is not None:
            prog = ctk.CTkProgressBar(self, progress_color=color, corner_radius=RADIUS_SM)
            prog.set(min(max(progress, 0), 1))
            prog.pack(anchor="w", padx=SPACING_MD, pady=(SPACING_SM, SPACING_MD), fill="x", expand=True)

    def _build_circular(self, parent, title, value, subtitle, progress, color, icon, **kwargs):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=SPACING_MD, pady=(SPACING_MD, SPACING_SM))

        if icon:
            ctk.CTkLabel(header, text=icon, font=(FONT_FAMILY, 16)).pack(side="left")

        ctk.CTkLabel(header, text=title, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY, wraplength=140).pack(side="left", padx=(SPACING_SM, 0), fill="x", expand=True)

        gauge_frame = ctk.CTkFrame(self, fg_color="transparent")
        gauge_frame.pack(anchor="w", padx=SPACING_MD, pady=(0, SPACING_SM))

        canvas_size = 64
        self._gauge_canvas = ctk.CTkCanvas(gauge_frame, width=canvas_size, height=canvas_size, bg=SURFACE, highlightthickness=0)
        self._gauge_canvas.pack(side="left")

        cx, cy = canvas_size / 2, canvas_size / 2
        radius = canvas_size / 2 - 6
        start_angle = 90
        full_angle = 360
        pct = min(max(progress, 0), 1)

        self._gauge_canvas.create_arc(cx - radius, cy - radius, cx + radius, cy + radius, start=start_angle, extent=full_angle, style="arc", outline=BORDER, width=5)
        extent = pct * full_angle
        self._gauge_canvas.create_arc(cx - radius, cy - radius, cx + radius, cy + radius, start=start_angle, extent=-extent, style="arc", outline=color, width=5)

        self._gauge_canvas.create_text(cx, cy - 4, text=value, font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), fill=TEXT_PRIMARY)
        self._gauge_canvas.create_text(cx, cy + 12, text=f"{int(pct*100)}%", font=(FONT_FAMILY, 9), fill=TEXT_SECONDARY)

        if subtitle:
            ctk.CTkLabel(self, text=subtitle, font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED, wraplength=160).pack(anchor="w", padx=SPACING_MD, pady=(0, SPACING_MD))


class StatusBadge(ctk.CTkFrame):
    """Badge statut pill moderne"""

    COLORS = {
        "validé": (GREEN, GREEN_BG, GREEN_BORDER),
        "en_cours": (ORANGE, ORANGE_BG, ORANGE_BORDER),
        "en_attente": (ACCENT, ACCENT_MUTED, BORDER),
        "non_demarre": (TEXT_MUTED, SURFACE_ELEVATED, BORDER),
        "online": (GREEN, GREEN_BG, GREEN_BORDER),
        "busy": (ORANGE, ORANGE_BG, ORANGE_BORDER),
        "offline": (TEXT_MUTED, SURFACE_ELEVATED, BORDER),
        "error": (RED, RED_BG, RED_BORDER),
        "default": (TEXT_SECONDARY, SURFACE_ELEVATED, BORDER),
    }

    def __init__(self, parent, status: str = "default", text: str = "", **kwargs):
        color, bg, border = self.COLORS.get(status, self.COLORS["default"])
        super().__init__(parent, fg_color=bg, corner_radius=999, border_width=1, border_color=border, **kwargs)
        display_text = text or status.replace("_", " ").title()
        ctk.CTkLabel(self, text=display_text, font=(FONT_FAMILY, FONT_SIZE_XS, "bold"), text_color=color, padx=SPACING_MD, pady=2).pack()


class SidebarNav(ctk.CTkFrame):
    """Sidebar navigation principale avec badge organisation"""

    def __init__(self, parent, on_navigate, **kwargs):
        super().__init__(parent, fg_color=SURFACE, corner_radius=0, border_width=0, width=SIDEBAR_WIDTH, **kwargs)
        self.on_navigate = on_navigate
        self.buttons = {}
        self.grid_propagate(False)
        self.grid_rowconfigure(1, weight=1)

        # Logo area
        logo = ctk.CTkFrame(self, fg_color="transparent")
        logo.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=SPACING_LG)
        ctk.CTkLabel(logo, text="🏗️", font=(FONT_FAMILY, 20)).pack(side="left")
        ctk.CTkLabel(logo, text="BTP AI Suite", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(side="left", padx=SPACING_SM)

        # Navigation
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.grid(row=1, column=0, sticky="nsew", padx=SPACING_SM)

        sections = [
            ("TABLEAU DE BORD", "🏠", "dashboard"),
            ("FLUX DE TRAVAIL", "🔄", "workflow"),
            ("VALIDATION & JALONS", "✅", "validation"),
            ("ORCHESTRATEUR", "🤖", "orchestrator"),
            ("PARAMÈTRES & MCP", "🔧", "settings"),
        ]

        for title, icon, key in sections:
            btn = ctk.CTkButton(
                nav_frame,
                text=f"  {icon}  {title}",
                font=(FONT_FAMILY, FONT_SIZE_BASE),
                anchor="w",
                height=40,
                fg_color="transparent",
                hover_color=BORDER,
                text_color=TEXT_SECONDARY,
                command=lambda k=key: self.on_navigate(k),
            )
            btn.pack(fill="x", pady=3)
            self.buttons[key] = btn

        # Étapes détaillées du projet BTP
        steps_frame = ctk.CTkFrame(nav_frame, fg_color="transparent")
        steps_frame.pack(fill="x", pady=(SPACING_MD, 0))

        ctk.CTkLabel(steps_frame, text="FLUX DE TRAVAIL (A → Z)", font=(FONT_FAMILY, FONT_SIZE_XS, "bold"), text_color=TEXT_MUTED, anchor="w").pack(fill="x", pady=(0, SPACING_XS))

        steps = [
            ("1.", "Études préliminaires"),
            ("2.", "Topographie"),
            ("3.", "Tracé en plan"),
            ("4.", "Profil en long"),
            ("5.", "Profil en travers"),
            ("6.", "Cubatures & Métrés"),
            ("7.", "Estimation & Devis"),
            ("8.", "Appel d'offres"),
            ("9.", "Exécution & Suivi"),
            ("10.", "Réception & Clôture"),
        ]

        for num, label in steps:
            step_btn = ctk.CTkButton(
                steps_frame,
                text=f"  {num}  {label}",
                font=(FONT_FAMILY, FONT_SIZE_XS),
                anchor="w",
                height=28,
                fg_color="transparent",
                hover_color=BORDER,
                text_color=TEXT_SECONDARY,
            )
            step_btn.pack(fill="x", pady=1)

        # Project selector
        self.project_btn = ctk.CTkButton(
            self,
            text="📂 RN12 — Aménagement PK 12+000 → 18+500",
            font=(FONT_FAMILY, FONT_SIZE_SM),
            anchor="w",
            height=36,
            fg_color=SURFACE_ELEVATED,
            hover_color=BORDER,
            text_color=TEXT_PRIMARY,
            border_width=1,
            border_color=BORDER,
        )
        self.project_btn.grid(row=2, column=0, sticky="ew", padx=SPACING_MD, pady=SPACING_MD)

        # Organisation badge
        org = ctk.CTkFrame(self, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
        org.grid(row=3, column=0, sticky="ew", padx=SPACING_MD, pady=(0, SPACING_MD))

        inner = ctk.CTkFrame(org, fg_color="transparent")
        inner.pack(fill="x", padx=SPACING_SM, pady=SPACING_SM)

        ctk.CTkLabel(inner, text="🏛️", font=(FONT_FAMILY, 16)).pack(side="left")
        ctk.CTkLabel(inner, text="DPE SIDI IFNI", font=(FONT_FAMILY, FONT_SIZE_SM, "bold"), text_color=TEXT_PRIMARY).pack(side="left", padx=SPACING_SM)
        ctk.CTkLabel(inner, text="● En ligne", font=(FONT_FAMILY, FONT_SIZE_XS), text_color=GREEN).pack(side="right")

    def set_active(self, key: str):
        for k, btn in self.buttons.items():
            if k == key:
                btn.configure(fg_color=BORDER, text_color=TEXT_PRIMARY)
            else:
                btn.configure(fg_color="transparent", text_color=TEXT_SECONDARY)


class RightPanel(ctk.CTkFrame):
    """Panneau droit divisé en 2: Assistant IA (haut) + Connecteurs MCP (bas)"""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=SURFACE, corner_radius=0, border_width=0, width=RIGHT_PANEL_WIDTH, **kwargs)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Top: AI Assistant
        top = ctk.CTkFrame(self, fg_color=SURFACE_ELEVATED, corner_radius=0, border_width=0)
        top.grid(row=0, column=0, sticky="nsew")
        top.grid_rowconfigure(1, weight=1)
        top.grid_columnconfigure(0, weight=1)

        header = ctk.CTkFrame(top, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, SPACING_SM))
        ctk.CTkLabel(header, text="Assistant IA", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(side="left")
        StatusBadge(header, status="online", text="Connecté").pack(side="right")

        self.chat = ctk.CTkTextbox(top, font=(FONT_FAMILY, FONT_SIZE_SM), fg_color=SURFACE, border_color=BORDER, border_width=1, corner_radius=RADIUS_MD)
        self.chat.grid(row=1, column=0, sticky="nsew", padx=SPACING_MD, pady=(0, SPACING_MD))

        self.chat.insert("end", "Prépare le profil en travers aux PK 12+350 avec largeur de chaussée 7m et talus 3/2.\n", "user")
        self.chat.insert("end", "Tâche comprise. L'agent 'Profil Travers' vient d'être lancé via MCP Civil 3D.\n", "assistant")
        self.chat.insert("end", "Je vais générer le profil au PK 12+350 avec les paramètres spécifiés.\n\n", "assistant")
        self.chat.insert("end", "Tâche terminée avec succès.\n", "success")

        self.chat.tag_config("user", foreground=ACCENT)
        self.chat.tag_config("assistant", foreground=TEXT_SECONDARY)
        self.chat.tag_config("success", foreground=GREEN)
        self.chat.configure(state="disabled")

        input_frame = ctk.CTkFrame(top, fg_color="transparent")
        input_frame.grid(row=2, column=0, sticky="ew", padx=SPACING_MD, pady=(0, SPACING_MD))

        self.chat_input = ctk.CTkEntry(input_frame, placeholder_text="Posez une question ou donnez un ordre...", font=(FONT_FAMILY, FONT_SIZE_SM))
        self.chat_input.pack(side="left", fill="x", expand=True, padx=(0, SPACING_SM))

        ctk.CTkButton(input_frame, text="➤", width=32, height=32, fg_color=ACCENT, hover_color=ACCENT_HOVER, corner_radius=RADIUS_SM, font=(FONT_FAMILY, 12)).pack(side="right")

        # Bottom: MCP Connectors
        bottom = ctk.CTkFrame(self, fg_color=SURFACE_ELEVATED, corner_radius=0, border_width=0)
        bottom.grid(row=1, column=0, sticky="nsew")
        bottom.grid_rowconfigure(1, weight=1)
        bottom.grid_columnconfigure(0, weight=1)

        header2 = ctk.CTkFrame(bottom, fg_color="transparent")
        header2.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, SPACING_SM))
        ctk.CTkLabel(header2, text="Connecteurs MCP actifs", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(side="left")

        self.mcp_list = ctk.CTkScrollableFrame(bottom, fg_color="transparent", border_width=0)
        self.mcp_list.grid(row=1, column=0, sticky="nsew", padx=SPACING_MD, pady=(0, SPACING_MD))

        mcps = [
            ("A", "AutoCAD / Civil 3D MCP", "Connecté", "online", "#EF4444"),
            ("C", "Covadis MCP", "Connecté", "online", "#10B981"),
            ("R", "Revit MCP", "Disponible", "busy", "#2563EB"),
            ("X1", "Excel MCP", "Connecté", "online", "#16A34A"),
            ("O", "OpenClaw MCP", "Actif", "online", "#7C3AED"),
            ("D", "Fichiers & OS MCP", "Connecté", "online", "#64748B"),
        ]
        for initial, name, status, color, accent in mcps:
            row = ctk.CTkFrame(self.mcp_list, fg_color=SURFACE, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
            row.pack(fill="x", pady=SPACING_XS)

            icon_frame = ctk.CTkFrame(row, width=28, height=28, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_SM, border_width=1, border_color=BORDER)
            icon_frame.pack(side="left", padx=SPACING_MD, pady=SPACING_SM)
            icon_frame.pack_propagate(False)
            ctk.CTkLabel(icon_frame, text=initial, font=(FONT_FAMILY, FONT_SIZE_XS, "bold"), text_color=accent).pack(expand=True)

            ctk.CTkLabel(row, text=name, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_PRIMARY).pack(side="left", padx=SPACING_SM)
            StatusBadge(row, status=color, text=status).pack(side="right", padx=SPACING_MD, pady=SPACING_SM)

        footer = ctk.CTkFrame(bottom, fg_color="transparent")
        footer.grid(row=2, column=0, sticky="ew", padx=SPACING_MD, pady=(0, SPACING_MD))
        ctk.CTkButton(footer, text="Gérer les connecteurs", font=(FONT_FAMILY, FONT_SIZE_XS), fg_color=SURFACE_ELEVATED, hover_color=BORDER, border_width=1, border_color=BORDER, corner_radius=RADIUS_MD).pack(fill="x")


class HeaderBar(ctk.CTkFrame):
    """Header principal avec breadcrumb, recherche, notifications, utilisateur"""

    def __init__(self, parent, project_name: str = "RN12 — Aménagement PK 12+000 → 18+500", **kwargs):
        super().__init__(parent, height=HEADER_HEIGHT, fg_color=SURFACE, corner_radius=0, border_width=0, **kwargs)
        self.grid_propagate(False)

        # Left: breadcrumb / project
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.pack(side="left", fill="y", padx=SPACING_LG)

        ctk.CTkLabel(left, text="🏠", font=(FONT_FAMILY, 16)).pack(side="left", padx=(0, SPACING_SM))
        ctk.CTkLabel(left, text=project_name, font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(side="left")

        # Center: search
        search = ctk.CTkEntry(self, placeholder_text="🔍  Rechercher...", width=260, height=32, font=(FONT_FAMILY, FONT_SIZE_SM), fg_color=SURFACE_ELEVATED, border_color=BORDER, border_width=1, corner_radius=RADIUS_MD)
        search.pack(side="left", padx=SPACING_XL)

        # Right: status + user
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.pack(side="right", fill="y", padx=SPACING_LG)

        StatusBadge(right, status="online", text="IA Connectée").pack(side="left", padx=SPACING_SM)
        ctk.CTkButton(right, text="OpenClaw", font=(FONT_FAMILY, FONT_SIZE_SM), fg_color=SURFACE_ELEVATED, hover_color=BORDER, width=90, height=28, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER).pack(side="left", padx=SPACING_SM)
        ctk.CTkLabel(right, text="Ing.", font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY).pack(side="left", padx=SPACING_SM)
        ctk.CTkLabel(right, text="ING", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=ACCENT, width=28, height=28, fg_color=SURFACE_ELEVATED, corner_radius=14).pack(side="left")


class StatusBar(ctk.CTkFrame):
    """Barre de statut en bas"""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, height=STATUSBAR_HEIGHT, fg_color=SURFACE, corner_radius=0, **kwargs)
        self.grid_propagate(False)
        ctk.CTkLabel(self, text="✅ Prêt", font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED).pack(side="left", padx=SPACING_LG)
        self.message = ctk.CTkLabel(self, text="", font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED)
        self.message.pack(side="left", padx=SPACING_LG)
        ctk.CTkLabel(self, text="v0.2.0 — BTP AI Suite", font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED).pack(side="right", padx=SPACING_LG)

    def set_message(self, msg: str):
        self.message.configure(text=msg)
