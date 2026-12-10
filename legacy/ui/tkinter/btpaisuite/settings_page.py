"""
Page Configuration - Services optionnels, base de données, IA, MCP
"""
from __future__ import annotations

import customtkinter as ctk

from src.ui.btpaisuite.theme import *
from src.ui.btpaisuite.widgets.common import KPICard, StatusBadge
from src.ui.btpaisuite.services import services


class SettingsPage(ctk.CTkFrame):
    """Page Configuration des services optionnels"""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=BACKGROUND, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, 0))
        ctk.CTkLabel(header, text="Configuration", font=(FONT_FAMILY, FONT_SIZE_LG, "bold"), text_color=TEXT_PRIMARY).pack(side="left")
        ctk.CTkLabel(header, text="Services optionnels", font=(FONT_FAMILY, FONT_SIZE_BASE), text_color=TEXT_MUTED).pack(side="left", padx=SPACING_SM)

        content = ctk.CTkScrollableFrame(self, fg_color=BACKGROUND, corner_radius=0)
        content.grid(row=1, column=0, sticky="nsew", padx=SPACING_LG, pady=(0, SPACING_LG))
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)

        kpi_row = ctk.CTkFrame(content, fg_color="transparent")
        kpi_row.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, SPACING_LG))
        connected = sum(1 for s in services.get_all_status().values() if s["connected"])
        total = len(services.services)
        KPICard(kpi_row, title="Services connectés", value=f"{connected}/{total}", subtitle="Prêts à l'emploi", color=GREEN if connected == total else ORANGE, icon="🔌").pack(side="left", fill="both", expand=True, padx=(0, SPACING_SM))
        KPICard(kpi_row, title="Mode Local", value="Activé", subtitle="Fonctionne sans services externes", color=ACCENT, icon="🛡️").pack(side="left", fill="both", expand=True, padx=SPACING_SM)

        services_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        services_frame.grid(row=1, column=0, sticky="nsew", padx=(0, SPACING_SM), pady=(0, SPACING_LG))
        ctk.CTkLabel(services_frame, text="Services MCP & API", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        self.service_buttons: dict[str, ctk.CTkButton] = {}
        self.service_status_labels: dict[str, ctk.CTkLabel] = {}

        for key, svc in services.get_all_status().items():
            row = ctk.CTkFrame(services_frame, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_MD)
            row.pack(fill="x", padx=SPACING_LG, pady=SPACING_XS)

            info_frame = ctk.CTkFrame(row, fg_color="transparent")
            info_frame.pack(side="left", fill="x", expand=True, padx=SPACING_MD, pady=SPACING_SM)
            ctk.CTkLabel(info_frame, text=svc["name"], font=(FONT_FAMILY, FONT_SIZE_BASE, "bold"), text_color=TEXT_PRIMARY, anchor="w").pack(fill="x")
            status_text = {
                "connected": "Connecté",
                "disconnected": "Déconnecté",
                "connecting": "Connexion...",
                "error": "Erreur",
                "unconfigured": "Non configuré",
            }.get(svc["status"], svc["status"])
            status_label = ctk.CTkLabel(info_frame, text=status_text, font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED, anchor="w")
            status_label.pack(fill="x")
            self.service_status_labels[key] = status_label

            status_color = {
                "connected": "online",
                "disconnected": "offline",
                "connecting": "busy",
                "error": "error",
                "unconfigured": "default",
            }.get(svc["status"], "default")
            StatusBadge(row, status=status_color, text=status_text).pack(side="right", padx=SPACING_SM)

            btn_text = "Désactiver" if svc["enabled"] else "Activer"
            btn_color = RED if svc["enabled"] else GREEN
            btn = ctk.CTkButton(row, text=btn_text, width=100, height=28, fg_color=btn_color, hover_color=RED_BG if svc["enabled"] else GREEN_BG, font=(FONT_FAMILY, FONT_SIZE_XS), command=lambda k=key: self._toggle_service(k))
            btn.pack(side="right", padx=SPACING_SM)
            self.service_buttons[key] = btn

            if svc["last_error"]:
                ctk.CTkLabel(row, text=svc["last_error"][:60], font=(FONT_FAMILY, FONT_SIZE_XS), text_color=RED_TEXT, anchor="w").pack(fill="x", padx=SPACING_MD, pady=(0, SPACING_SM))

        db_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        db_frame.grid(row=1, column=1, sticky="nsew", padx=(SPACING_SM, 0), pady=(0, SPACING_LG))
        ctk.CTkLabel(db_frame, text="Base de données", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        ctk.CTkLabel(db_frame, text="Chemin SQLite", font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY).pack(anchor="w", padx=SPACING_LG, pady=(0, SPACING_SM))
        self.db_path = ctk.CTkEntry(db_frame, font=(FONT_FAMILY, FONT_SIZE_SM))
        self.db_path.pack(fill="x", padx=SPACING_LG, pady=(0, SPACING_MD))
        self.db_path.insert(0, services.services["database"].config.get("path", "data/btp.db"))
        ctk.CTkButton(db_frame, text="Connecter", fg_color=ACCENT, hover_color=ACCENT_HOVER, font=(FONT_FAMILY, FONT_SIZE_SM), command=self._connect_db).pack(anchor="e", padx=SPACING_LG, pady=(0, SPACING_MD))

        ai_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        ai_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(0, SPACING_LG))
        ctk.CTkLabel(ai_frame, text="Intelligence Artificielle", font=(FONT_FAMILY, FONT_SIZE_MD, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_MD))

        ctk.CTkLabel(ai_frame, text="Clé API OpenRouter (optionnelle)", font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY).pack(anchor="w", padx=SPACING_LG, pady=(0, SPACING_SM))
        self.api_key = ctk.CTkEntry(ai_frame, font=(FONT_FAMILY, FONT_SIZE_SM), show="•")
        self.api_key.pack(fill="x", padx=SPACING_LG, pady=(0, SPACING_MD))
        self.api_key.insert(0, services.services["openrouter"].config.get("api_key", ""))
        ctk.CTkButton(ai_frame, text="Tester la connexion", fg_color=ACCENT, hover_color=ACCENT_HOVER, font=(FONT_FAMILY, FONT_SIZE_SM), command=self._test_openrouter).pack(anchor="e", padx=SPACING_LG, pady=(0, SPACING_MD))

    def _toggle_service(self, key: str) -> None:
        svc = services.services[key]
        if svc.enabled:
            services.disable(key)
            self.service_buttons[key].configure(text="Activer", fg_color=GREEN, hover_color=GREEN_BG)
        else:
            services.enable(key)
            self.service_buttons[key].configure(text="Désactiver", fg_color=RED, hover_color=RED_BG)
            services.connect(key)
        self._refresh_status(key)

    def _refresh_status(self, key: str) -> None:
        svc = services.get_status(key)
        status_text = {
            "connected": "Connecté",
            "disconnected": "Déconnecté",
            "connecting": "Connexion...",
            "error": "Erreur",
            "unconfigured": "Non configuré",
        }.get(svc.status.value, svc.status.value)
        self.service_status_labels[key].configure(text=status_text)

    def _connect_db(self) -> None:
        path = self.db_path.get().strip()
        if not path:
            return
        services.enable("database", {"path": path})
        result = services.connect("database")
        print(f"Connexion DB: {result}")

    def _test_openrouter(self) -> None:
        api_key = self.api_key.get().strip()
        if not api_key:
            return
        services.enable("openrouter", {"api_key": api_key})
        result = services.connect("openrouter")
        print(f"OpenRouter: {result}")
