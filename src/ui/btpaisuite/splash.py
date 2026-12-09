"""
Splash screen BTP AI Suite
Affichage au démarrage + vérification des prérequis
"""
from __future__ import annotations

import threading
import time
import customtkinter as ctk
from pathlib import Path
import sys

from src.ui.btpaisuite.theme import *


class SplashScreen:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("BTP AI Suite")
        self.root.geometry("500x300")
        self.root.resizable(False, False)
        self.root.configure(fg_color=BACKGROUND)

        # Centrer
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w - 500) // 2
        y = (screen_h - 300) // 2
        self.root.geometry(f"500x300+{x}+{y}")

        # Override fermeture
        self.root.protocol("WM_DELETE_WINDOW", self.close)

        self._build_ui()
        self._run_checks()

    def _build_ui(self):
        container = ctk.CTkFrame(self.root, fg_color=BACKGROUND)
        container.pack(fill="both", expand=True, padx=SPACING_LG, pady=SPACING_LG)

        ctk.CTkLabel(container, text="🏗️", font=(FONT_FAMILY, 48)).pack(pady=(SPACING_LG, SPACING_MD))
        ctk.CTkLabel(container, text="BTP AI Suite", font=(FONT_FAMILY, FONT_SIZE_LG, "bold"), text_color=TEXT_PRIMARY).pack()
        ctk.CTkLabel(container, text="Pilotage de projets BTP augmenté par IA", font=(FONT_FAMILY, FONT_SIZE_BASE), text_color=TEXT_SECONDARY).pack(pady=(0, SPACING_LG))

        self.status_label = ctk.CTkLabel(container, text="Initialisation...", font=(FONT_FAMILY, FONT_SIZE_BASE), text_color=TEXT_MUTED)
        self.status_label.pack()

        self.progress = ctk.CTkProgressBar(container, width=300, mode="indeterminate")
        self.progress.pack(pady=SPACING_LG)
        self.progress.start()

        self.checks_frame = ctk.CTkScrollableFrame(container, height=120, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        self.checks_frame.pack(fill="x", pady=(0, SPACING_LG))

    def _add_check(self, name: str, ok: bool):
        color = GREEN if ok else RED
        status = "✅" if ok else "❌"
        ctk.CTkLabel(self.checks_frame, text=f"{status} {name}", font=(FONT_FAMILY, 12), text_color=color, anchor="w").pack(fill="x", padx=SPACING_MD, pady=2)

    def _run_checks(self):
        def checks():
            time.sleep(0.5)
            checks_list = []

            # Python
            checks_list.append(("Python 3.11+", sys.version_info >= (3, 11)))

            # Dépendances
            deps = {
                "pandas": "Pandas",
                "numpy": "NumPy",
                "openpyxl": "OpenPyXL",
                "pdfplumber": "PDFPlumber",
                "customtkinter": "CustomTkinter",
                "PIL": "Pillow",
            }
            for mod, name in deps.items():
                try:
                    __import__(mod)
                    checks_list.append((name, True))
                except Exception:
                    checks_list.append((name, False))

            # Fichiers projet
            root = Path(__file__).parent.parent
            files = ["src/core/math_engine.py", "src/agents/legal_agent.py", "src/ui/btpaisuite/main.py"]
            for f in files:
                checks_list.append((f, (root / f).exists()))

            # Dossiers
            for d in ["data/uploads", "data/outputs"]:
                checks_list.append((d, (root / d).exists()))

            # MCP
            try:
                from src.mcp.clients.autocad_client import AutoCADMCPClient
                checks_list.append(("AutoCAD MCP client", True))
            except Exception:
                checks_list.append(("AutoCAD MCP client", False))

            try:
                from src.mcp.clients.revit_client import RevitMCPClient
                checks_list.append(("Revit MCP client", True))
            except Exception:
                checks_list.append(("Revit MCP client", False))

            try:
                from src.mcp.clients.excel_client import ExcelMCPClient
                checks_list.append(("Excel MCP client", True))
            except Exception:
                checks_list.append(("Excel MCP client", False))

            running = getattr(self.root, "tk", None) is not None
            for name, ok in checks_list:
                if running:
                    try:
                        self.root.after(0, lambda n=name, o=ok: self._add_check(n, o))
                    except RuntimeError:
                        running = False
                time.sleep(0.1)

            if running:
                try:
                    self.root.after(0, lambda: self.status_label.configure(text="Vérifications terminées. Lancement...", text_color=GREEN))
                except RuntimeError:
                    pass
                time.sleep(1)
                try:
                    self.root.after(0, self.close)
                except RuntimeError:
                    self.close()

        threading.Thread(target=checks, daemon=True).start()

    def close(self):
        self.progress.stop()
        self.root.destroy()

    def show(self):
        self.root.mainloop()
        return True


def show_splash() -> bool:
    try:
        splash = SplashScreen()
        splash.show()
        return True
    except Exception as e:
        print(f"Erreur splash screen: {e}")
        return False


if __name__ == "__main__":
    show_splash()
