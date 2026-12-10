"""
Page MCP Manager - Centre de contrôle des connecteurs optionnels
"""
from __future__ import annotations

import customtkinter as ctk

from src.ui.btpaisuite.theme import *
from src.ui.btpaisuite.widgets.common import StatusBadge
from src.ui.btpaisuite.services import services


class MCPManagerPage(ctk.CTkFrame):
    """Centre de contrôle MCP - Vue tableau + détails"""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=BACKGROUND, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, 0))
        ctk.CTkLabel(header, text="Connecteurs MCP", font=(FONT_FAMILY, FONT_SIZE_LG, "bold"), text_color=TEXT_PRIMARY).pack(side="left")
        ctk.CTkButton(header, text="Tout connecter", fg_color=GREEN, hover_color=GREEN_BG, font=(FONT_FAMILY, FONT_SIZE_SM), height=32, command=self._connect_all).pack(side="right", padx=SPACING_SM)
        ctk.CTkButton(header, text="Tout déconnecter", fg_color=RED_BG, hover_color=RED, font=(FONT_FAMILY, FONT_SIZE_SM), height=32, command=self._disconnect_all).pack(side="right")

        table_frame = ctk.CTkFrame(self, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        table_frame.grid(row=1, column=0, sticky="nsew", padx=SPACING_LG, pady=(0, SPACING_LG))
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        hdr = ctk.CTkFrame(table_frame, fg_color=SURFACE_ELEVATED, corner_radius=0, height=36)
        hdr.pack(fill="x", padx=SPACING_LG, pady=(SPACING_LG, SPACING_SM))
        for col, w in [("Service", 220), ("Logiciel", 160), ("État", 120), ("Dernière action", 220), ("Actions", 180)]:
            ctk.CTkLabel(hdr, text=col, font=(FONT_FAMILY, FONT_SIZE_SM, "bold"), text_color=TEXT_SECONDARY, width=w, anchor="w").pack(side="left", padx=SPACING_SM)

        self._rows: dict[str, dict[str, ctk.CTkBaseClass]] = {}
        for key, svc in services.get_all_status().items():
            row = ctk.CTkFrame(table_frame, fg_color="transparent", height=40)
            row.pack(fill="x", padx=SPACING_LG, pady=SPACING_XS)

            ctk.CTkLabel(row, text=svc["name"], font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_PRIMARY, width=220, anchor="w").pack(side="left", padx=SPACING_SM)
            ctk.CTkLabel(row, text=svc.get("software", key), font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY, width=160, anchor="w").pack(side="left", padx=SPACING_SM)
            status_text = {
                "connected": "Connecté",
                "disconnected": "Déconnecté",
                "connecting": "Connexion...",
                "error": "Erreur",
                "unconfigured": "Non configuré",
            }.get(svc["status"], svc["status"])
            status_color = {
                "connected": "online",
                "disconnected": "offline",
                "connecting": "busy",
                "error": "error",
                "unconfigured": "default",
            }.get(svc["status"], "default")
            badge = StatusBadge(row, status=status_color, text=status_text)
            badge.pack(side="left", padx=SPACING_SM)

            ctk.CTkLabel(row, text=svc.get("last_action", "—"), font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_MUTED, width=220, anchor="w").pack(side="left", padx=SPACING_SM)

            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.pack(side="left", padx=SPACING_SM)
            ctk.CTkButton(actions, text="Connecter", width=80, height=26, fg_color=SURFACE_ELEVATED, hover_color=BORDER, font=(FONT_FAMILY, FONT_SIZE_XS), command=lambda k=key: self._connect_one(k)).pack(side="left", padx=2)
            ctk.CTkButton(actions, text="Détails", width=70, height=26, fg_color=SURFACE_ELEVATED, hover_color=BORDER, font=(FONT_FAMILY, FONT_SIZE_XS)).pack(side="left", padx=2)
            self._rows[key] = {"badge": badge, "status_text": status_text}

    def _connect_all(self) -> None:
        for key, svc in services.services.items():
            if svc.enabled:
                services.connect(key)
        self._refresh()

    def _disconnect_all(self) -> None:
        for key in list(services.services.keys()):
            services.disconnect(key)
        self._refresh()

    def _connect_one(self, key: str) -> None:
        services.connect(key)
        self._refresh()

    def _refresh(self) -> None:
        for key, row in self._rows.items():
            svc = services.get_status(key)
            status_text = {
                "connected": "Connecté",
                "disconnected": "Déconnecté",
                "connecting": "Connexion...",
                "error": "Erreur",
                "unconfigured": "Non configuré",
            }.get(svc.status.value, svc.status.value)
            status_color = {
                "connected": "online",
                "disconnected": "offline",
                "connecting": "busy",
                "error": "error",
                "unconfigured": "default",
            }.get(svc.status.value, "default")
            row["badge"].configure(text=status_text)
            row["badge"].configure(fg_color=StatusBadge.COLORS[status_color][1])
            row["badge"].configure(text_color=StatusBadge.COLORS[status_color][0])

