"""
BTP AI Suite - Application principale - Layout Enterprise SaaS 3 colonnes
"""
from __future__ import annotations

import customtkinter as ctk
from typing import Optional

from src.ui.btpaisuite.theme import *
from src.ui.btpaisuite.widgets.common import SidebarNav, RightPanel, StatusBar, HeaderBar


class BTPAISuiteApp(ctk.CTk):
    """Application principale BTP AI Suite - Layout grille 3 colonnes strict"""

    def __init__(self):
        super().__init__()

        # Configuration fenêtre
        self.title("BTP AI Suite — Pilotage de projets BTP augmenté par IA")
        self.geometry("1600x1000")
        self.minsize(1400, 900)

        # Thème sombre
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        # Fond global - pas de scroll global
        self.configure(fg_color=BACKGROUND)

        # Layout principal: sidebar | content | right panel
        # Grille stricte: 240px | 1fr | 340px
        self.grid_columnconfigure(0, weight=0, minsize=SIDEBAR_WIDTH)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=0, minsize=RIGHT_PANEL_WIDTH)
        self.grid_rowconfigure(0, weight=0, minsize=HEADER_HEIGHT)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=0, minsize=STATUSBAR_HEIGHT)

        # Sidebar
        self.sidebar = SidebarNav(self, on_navigate=self.navigate_to)
        self.sidebar.grid(row=0, rowspan=2, column=0, sticky="nsew")

        # Header
        self.header = HeaderBar(self, project_name="RN12 — Aménagement PK 12+000 → 18+500")
        self.header.grid(row=0, column=1, columnspan=2, sticky="ew")

        # Content area - pas de scroll global, les pages internes gèrent leur propre scroll
        self.content = ctk.CTkFrame(self, fg_color=BACKGROUND, corner_radius=0)
        self.content.grid(row=1, column=1, sticky="nsew")

        # Right panel (Assistant IA + MCP)
        self.right_panel = RightPanel(self)
        self.right_panel.grid(row=1, column=2, sticky="nsew")

        # Status bar
        self.statusbar = StatusBar(self)
        self.statusbar.grid(row=2, column=0, columnspan=3, sticky="ew")

        # Pages registry
        self.pages: dict[str, ctk.CTkFrame] = {}
        self.current_page: Optional[str] = None

        # Charger les pages
        self._load_pages()

        # Page par défaut
        self.navigate_to("dashboard")

    def _load_pages(self):
        """Charge toutes les pages de l'application"""
        from src.ui.btpaisuite.dashboard import DashboardPage
        from src.ui.btpaisuite.project import ProjectPage
        from src.ui.btpaisuite.workflow import WorkflowPage
        from src.ui.btpaisuite.ai_assistant import AIAssistantPage
        from src.ui.btpaisuite.mcp_manager import MCPManagerPage
        from src.ui.btpaisuite.validation import ValidationPage
        from src.ui.btpaisuite.admin import AdminPage
        from src.ui.btpaisuite.metres import MetresPage
        from src.ui.btpaisuite.settings_page import SettingsPage
        from src.ui.btpaisuite.workflow import WorkflowPage
        from src.ui.btpaisuite.agent_orchestrator import AgentOrchestratorPage

        page_classes = {
            "dashboard": DashboardPage,
            "workflow": WorkflowPage,
            "validation": ValidationPage,
            "settings": SettingsPage,
            "orchestrator": AgentOrchestratorPage,
        }

        for key, page_cls in page_classes.items():
            frame = ctk.CTkFrame(self.content, fg_color=BACKGROUND, corner_radius=0)
            self.pages[key] = frame
            # Page content will be built on first show

    def navigate_to(self, page_key: str):
        """Navigation vers une page"""
        # Hide all pages
        for page in self.pages.values():
            if page.winfo_ismapped():
                page.pack_forget()

        # Show selected page
        page = self.pages.get(page_key)
        if page:
            page.pack(fill="both", expand=True)
            # Build page content on first show
            if not hasattr(page, "_built"):
                self._build_page(page, page_key)
                page._built = True
            self.current_page = page_key
            self.sidebar.set_active(page_key)
            self.statusbar.set_message(f"Page: {page_key}")

    def _build_page(self, page: ctk.CTkFrame, page_key: str):
        """Construit le contenu d'une page à la première ouverture"""
        for child in page.winfo_children():
            child.destroy()

        if page_key == "dashboard":
            from src.ui.btpaisuite.dashboard import DashboardPage
            DashboardPage(page, on_navigate=self.navigate_to).pack(fill="both", expand=True)

        elif page_key == "workflow":
            from src.ui.btpaisuite.workflow import WorkflowPage
            WorkflowPage(page).pack(fill="both", expand=True)

        elif page_key == "validation":
            from src.ui.btpaisuite.validation import ValidationPage
            ValidationPage(page).pack(fill="both", expand=True)

        elif page_key == "settings":
            from src.ui.btpaisuite.settings_page import SettingsPage
            SettingsPage(page).pack(fill="both", expand=True)

        elif page_key == "orchestrator":
            from src.ui.btpaisuite.agent_orchestrator import AgentOrchestratorPage
            AgentOrchestratorPage(page).pack(fill="both", expand=True)


def main():
    from src.ui.btpaisuite.splash import show_splash
    show_splash()
    app = BTPAISuiteApp()
    app.mainloop()


if __name__ == "__main__":
    main()
