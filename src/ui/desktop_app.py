"""
Interface Desktop Style Steam/Origin - CustomTkinter
Thème sombre, sidebar navigation, onglets, panneaux dockables
"""
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
import json
from pathlib import Path
import threading
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.math_engine import MathematicalEngine, create_sample_bpde, create_sample_offer
from src.agents.legal_agent import LegalAgent
from src.agents.concepteur_agent import ConcepteurAgent
from src.core.config import settings
from src.orchestrator.real_mcp_orchestrator import get_orchestrator


# Configuration thème "Steam/Origin"
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# Couleurs custom style Steam
STEAM_BG = "#1b2838"
STEAM_PANEL = "#2a475e"
STEAM_ACCENT = "#66c0f4"
STEAM_TEXT = "#c7d5e0"
STEAM_GREEN = "#4ca64c"
STEAM_RED = "#e74c3c"
STEAM_ORANGE = "#f39c12"


class SteamStyleApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("🏗️ Assistant Ingénierie Publique - Desktop")
        self.geometry("1400x900")
        self.minsize(1200, 800)

        # Variables
        self.math_engine = MathematicalEngine()
        self.legal_agent = LegalAgent()
        self.concepteur_agent = ConcepteurAgent()
        self.bpde_file = None
        self.offer_file = None
        self.admin_files = []
        self.fin_results = None
        self.legal_results = None
        self.validated_j2 = False
        self.validated_j3 = False
        self.orchestrator = get_orchestrator()
        self.mcp_status = {}

        # Layout principal
        self._setup_layout()
        self._setup_sidebar()
        self._setup_main_content()
        self._setup_statusbar()

        # Charger page par défaut
        self.show_page("financier")

    def _setup_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

    def _setup_sidebar(self):
        # Sidebar fixe style Steam
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color=STEAM_PANEL)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # Logo / Titre
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=20, pady=20)

        ctk.CTkLabel(logo_frame, text="🏗️", font=("Segoe UI", 32)).pack()
        ctk.CTkLabel(logo_frame, text="Assistant Ingénierie", font=("Segoe UI", 16, "bold"), text_color=STEAM_ACCENT).pack()
        ctk.CTkLabel(logo_frame, text="Publique", font=("Segoe UI", 16, "bold"), text_color=STEAM_ACCENT).pack()
        ctk.CTkLabel(logo_frame, text="v0.1.0 - Macro-HITL", font=("Segoe UI", 10), text_color="gray").pack(pady=(5,0))

        ctk.CTkFrame(self.sidebar, height=2, fg_color="#3d5a7a").pack(fill="x", padx=15, pady=10)

        # Navigation Jalons
        nav_label = ctk.CTkLabel(self.sidebar, text="JALONS", font=("Segoe UI", 11, "bold"), text_color=STEAM_ACCENT)
        nav_label.pack(anchor="w", padx=20, pady=(10, 5))

        self.nav_buttons = {}
        for jalon_id, jalon_info in [
            ("cao", ("🏗️", "Jalon 1 - Conception/CAO", "MCP AutoCAD, Covadis, Revit")),
            ("juridique", ("⚖️", "Jalon 2 - Juridique/Admin", "OCR, DC1/DC2, Attestations")),
            ("financier", ("💰", "Jalon 3 - Financier/BPDE", "Recalcul, Écarts, Mieux-disant")),
        ]:
            btn = self._create_nav_button(jalon_id, jalon_info[0], jalon_info[1], jalon_info[2])
            self.nav_buttons[jalon_id] = btn

        ctk.CTkFrame(self.sidebar, height=2, fg_color="#3d5a7a").pack(fill="x", padx=15, pady=20)

        # Outils rapides
        tools_label = ctk.CTkLabel(self.sidebar, text="OUTILS", font=("Segoe UI", 11, "bold"), text_color=STEAM_ACCENT)
        tools_label.pack(anchor="w", padx=20, pady=(10, 5))

        ctk.CTkButton(self.sidebar, text="📄 Générer BPDE exemple", command=self.gen_bpde, fg_color="#2a475e", hover_color="#3d5a7a").pack(fill="x", padx=15, pady=3)
        ctk.CTkButton(self.sidebar, text="📄 Générer Offre (avec erreurs)", command=self.gen_offer, fg_color="#2a475e", hover_color="#3d5a7a").pack(fill="x", padx=15, pady=3)
        ctk.CTkButton(self.sidebar, text="📁 Ouvrir dossier exports", command=self.open_outputs, fg_color="#2a475e", hover_color="#3d5a7a").pack(fill="x", padx=15, pady=3)
        ctk.CTkButton(self.sidebar, text="🔌 Connecter MCP (AutoCAD/Revit/Excel)", command=self.connect_mcp_real, fg_color=STEAM_GREEN, hover_color="#3d8b3d").pack(fill="x", padx=15, pady=3)
        self.mcp_status_label = ctk.CTkLabel(self.sidebar, text="MCP: non connecte", font=("Segoe UI", 9), text_color="gray")
        self.mcp_status_label.pack(fill="x", padx=15, pady=(0, 3))

        ctk.CTkFrame(self.sidebar, height=2, fg_color="#3d5a7a").pack(fill="x", padx=15, pady=20)

        # Paramètres
        settings_label = ctk.CTkLabel(self.sidebar, text="PARAMÈTRES", font=("Segoe UI", 11, "bold"), text_color=STEAM_ACCENT)
        settings_label.pack(anchor="w", padx=20, pady=(10, 5))

        tol_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        tol_frame.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(tol_frame, text="Tolérance calcul (€):", font=("Segoe UI", 11)).pack(side="left")
        self.tol_entry = ctk.CTkEntry(tol_frame, width=60)
        self.tol_entry.insert(0, "0.01")
        self.tol_entry.pack(side="right")

        # Version
        ctk.CTkLabel(self.sidebar, text="v0.1.0 - Prototype PFE", font=("Segoe UI", 9), text_color="gray").pack(side="bottom", pady=15)

    def _create_nav_button(self, jalon_id, icon, title, desc):
        frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        frame.pack(fill="x", padx=10, pady=3)

        btn = ctk.CTkButton(
            frame,
            text=f"  {icon}  {title}",
            font=("Segoe UI", 12),
            anchor="w",
            height=40,
            fg_color="transparent",
            hover_color="#3d5a7a",
            command=lambda: self.show_page(jalon_id)
        )
        btn.pack(fill="x")

        # Description sous le bouton
        ctk.CTkLabel(frame, text=f"      {desc}", font=("Segoe UI", 9), text_color="gray", anchor="w").pack(fill="x", pady=(0, 5))

        return btn

    def _setup_main_content(self):
        # Zone principale avec onglets style Steam
        self.main_frame = ctk.CTkFrame(self, fg_color=STEAM_BG, corner_radius=0)
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)

        # Header avec fil d'Ariane
        self.header = ctk.CTkFrame(self.main_frame, height=60, fg_color=STEAM_PANEL, corner_radius=0)
        self.header.grid(row=0, column=0, sticky="ew")
        self.header.grid_propagate(False)

        self.breadcrumb = ctk.CTkLabel(self.header, text="🏠 Accueil > Jalon 3 - Financier", font=("Segoe UI", 14, "bold"), text_color=STEAM_ACCENT)
        self.breadcrumb.pack(side="left", padx=20, pady=15)

        # Zone contenu avec scroll
        self.content = ctk.CTkScrollableFrame(self.main_frame, fg_color=STEAM_BG, corner_radius=0)
        self.content.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.content.grid_columnconfigure(0, weight=1)

    def _setup_statusbar(self):
        self.statusbar = ctk.CTkFrame(self, height=30, fg_color=STEAM_PANEL, corner_radius=0)
        self.statusbar.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.statusbar.grid_propagate(False)

        self.status_label = ctk.CTkLabel(self.statusbar, text="✅ Prêt - Sélectionnez un jalon", font=("Segoe UI", 10), text_color=STEAM_TEXT)
        self.status_label.pack(side="left", padx=15, pady=5)

        self.progress = ctk.CTkProgressBar(self.statusbar, width=200, mode="indeterminate")
        self.progress.pack(side="right", padx=15, pady=5)
        self.progress.set(0)

    def show_page(self, page_id):
        # Mettre à jour navigation
        for jid, btn in self.nav_buttons.items():
            if jid == page_id:
                btn.configure(fg_color="#3d5a7a", text_color=STEAM_ACCENT)
            else:
                btn.configure(fg_color="transparent", text_color=STEAM_TEXT)

        # Mettre à jour fil d'Ariane
        names = {"cao": "🏗️ Jalon 1 - Conception/CAO", "juridique": "⚖️ Jalon 2 - Juridique/Admin", "financier": "💰 Jalon 3 - Financier/BPDE"}
        self.breadcrumb.configure(text=f"🏠 Accueil > {names.get(page_id, page_id)}")

        # Nettoyer contenu
        for widget in self.content.winfo_children():
            widget.destroy()

        # Charger page
        if page_id == "cao":
            self._build_page_cao()
        elif page_id == "juridique":
            self._build_page_juridique()
        elif page_id == "financier":
            self._build_page_financier()

        self.status_label.configure(text=f"📄 {names.get(page_id, page_id)} chargé")

    # ===== PAGE CAO =====
    def _build_page_cao(self):
        # Hero section
        hero = ctk.CTkFrame(self.content, fg_color=STEAM_PANEL, corner_radius=10)
        hero.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(hero, text="🏗️ Jalon 1 - Conception & CAO", font=("Segoe UI", 22, "bold"), text_color=STEAM_ACCENT).pack(pady=15)
        ctk.CTkLabel(hero, text="Génération géométrique, import topographie, tracé réseaux, modélisation BIM", font=("Segoe UI", 12), text_color=STEAM_TEXT).pack(pady=(0, 15))

        # Grid 2 colonnes
        grid = ctk.CTkFrame(self.content, fg_color="transparent")
        grid.pack(fill="both", expand=True)
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        # Colonne gauche - Opérations MCP
        left = ctk.CTkFrame(grid, fg_color=STEAM_PANEL, corner_radius=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 7), pady=5)

        ctk.CTkLabel(left, text="📐 Opérations Disponibles (via MCP)", font=("Segoe UI", 14, "bold"), text_color=STEAM_ACCENT).pack(anchor="w", padx=15, pady=10)

        ops = [
            ("📍", "Importer points topographiques (CSV) → AutoCAD"),
            ("📏", "Tracer polylignes / alignements / profils"),
            ("📊", "Calculer cubatures (Covadis - prismes/carroyage)"),
            ("🌊", "Tracer réseaux EU/EP/EA (pentes, regards auto)"),
            ("📐", "Générer profils en long / en travers"),
            ("💾", "Exporter plans DWG/DXF/PDF/IFC"),
            ("🏢", "Synchroniser avec Revit (murs, dalles, poteaux)"),
        ]

        for icon, text in ops:
            row = ctk.CTkFrame(left, fg_color="transparent")
            row.pack(fill="x", padx=15, pady=4)
            ctk.CTkLabel(row, text=icon, font=("Segoe UI", 14)).pack(side="left", padx=(0, 10))
            ctk.CTkLabel(row, text=text, font=("Segoe UI", 11), text_color=STEAM_TEXT, anchor="w").pack(side="left", fill="x")

        ctk.CTkButton(left, text="🔌 Connecter AutoCAD (MCP)", command=self.mcp_connect_autocad, fg_color=STEAM_ACCENT, hover_color="#5ab0e0").pack(fill="x", padx=15, pady=15)

        # Colonne droite - Config MCP
        right = ctk.CTkFrame(grid, fg_color=STEAM_PANEL, corner_radius=10)
        right.grid(row=0, column=1, sticky="nsew", padx=(7, 0), pady=5)

        ctk.CTkLabel(right, text="🔧 Configuration MCP Requise", font=("Segoe UI", 14, "bold"), text_color=STEAM_ACCENT).pack(anchor="w", padx=15, pady=10)

        config_text = """Serveurs MCP à configurer :

1. AutoCAD MCP (src/mcp/autocad_mcp.py)
   - pyautocad ou comtypes
   - Expose: add_line, add_polyline, add_text, run_command, execute_lisp

2. Covadis MCP (src/mcp/covadis_mcp.py)
   - COM Automation Covadis
   - Expose: importer_topo, cubatures, réseaux, profils

3. Revit MCP (src/mcp/revit_mcp.py)
   - pyRevit / Revit API
   - Expose: create_wall, create_floor, export_ifc

Client unifié: src/mcp/unified_client.py"""
        ctk.CTkLabel(right, text=config_text, font=("Consolas", 10), text_color=STEAM_TEXT, justify="left").pack(anchor="w", padx=15, pady=5)

        # Test import topo
        ctk.CTkFrame(right, height=2, fg_color="#3d5a7a").pack(fill="x", padx=15, pady=10)
        ctk.CTkLabel(right, text="📤 Test Import Points Topographiques", font=("Segoe UI", 13, "bold"), text_color=STEAM_ACCENT).pack(anchor="w", padx=15, pady=5)

        topo_frame = ctk.CTkFrame(right, fg_color="transparent")
        topo_frame.pack(fill="x", padx=15, pady=5)
        ctk.CTkButton(topo_frame, text="📂 Charger CSV Points", command=self.load_topo_csv, fg_color="#2a475e").pack(side="left", padx=(0, 10))
        self.topo_label = ctk.CTkLabel(topo_frame, text="Aucun fichier", text_color="gray")
        self.topo_label.pack(side="left")

        self.topo_preview = ctk.CTkTextbox(right, height=150, font=("Consolas", 9))
        self.topo_preview.pack(fill="x", padx=15, pady=5)
        self.topo_preview.insert("1.0", "Aperçu des points (Numéro, X, Y, Z, Code)...")

        # Agent concepteur IA
        ctk.CTkFrame(right, height=2, fg_color="#3d5a7a").pack(fill="x", padx=15, pady=10)
        ctk.CTkLabel(right, text="🤖 Agent Concepteur (IA)", font=("Segoe UI", 13, "bold"), text_color=STEAM_ACCENT).pack(anchor="w", padx=15, pady=5)
        ctk.CTkLabel(right, text="Génération CAO depuis texte naturel", font=("Segoe UI", 10), text_color="gray").pack(anchor="w", padx=15)

        prompt_frame = ctk.CTkFrame(right, fg_color="transparent")
        prompt_frame.pack(fill="x", padx=15, pady=5)
        self.concepteur_prompt = ctk.CTkEntry(prompt_frame, placeholder_text="Ex: Crée un mur de 12m entre (0,0) et (12,0) RDC", width=400)
        self.concepteur_prompt.pack(side="left", padx=(0, 10))
        ctk.CTkButton(prompt_frame, text="Générer", command=self.run_concepteur, fg_color=STEAM_ACCENT, width=100).pack(side="left")
        self.concepteur_result = ctk.CTkTextbox(right, height=120, font=("Consolas", 9))
        self.concepteur_result.pack(fill="x", padx=15, pady=5)
        self.concepteur_result.insert("1.0", "Résultat de l'agent concepteur...")

    # ===== PAGE JURIDIQUE =====
    def _build_page_juridique(self):
        hero = ctk.CTkFrame(self.content, fg_color=STEAM_PANEL, corner_radius=10)
        hero.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(hero, text="⚖️ Jalon 2 - Analyse Juridique & Administrative", font=("Segoe UI", 22, "bold"), text_color=STEAM_ACCENT).pack(pady=15)
        ctk.CTkLabel(hero, text="OCR + Vérification pièces obligatoires - Détection cachet/signature - Score conformité", font=("Segoe UI", 12), text_color=STEAM_TEXT).pack(pady=(0, 15))

        # Upload zone
        upload_frame = ctk.CTkFrame(self.content, fg_color=STEAM_PANEL, corner_radius=10)
        upload_frame.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(upload_frame, text="📁 Dossier Administratif Candidat", font=("Segoe UI", 14, "bold"), text_color=STEAM_ACCENT).pack(anchor="w", padx=15, pady=10)

        # Row 1: Files
        row1 = ctk.CTkFrame(upload_frame, fg_color="transparent")
        row1.pack(fill="x", padx=15, pady=5)
        ctk.CTkButton(row1, text="📂 Ajouter Pièces (PDF/Images)", command=self.add_admin_files, fg_color=STEAM_ACCENT, hover_color="#5ab0e0").pack(side="left", padx=(0, 10))
        self.admin_count_label = ctk.CTkLabel(row1, text="0 fichier(s)", text_color=STEAM_TEXT)
        self.admin_count_label.pack(side="left", padx=10)
        ctk.CTkButton(row1, text="🗑️ Vider", command=self.clear_admin_files, fg_color="#e74c3c", hover_color="#c0392b").pack(side="left", padx=10)

        # Row 2: Candidat
        row2 = ctk.CTkFrame(upload_frame, fg_color="transparent")
        row2.pack(fill="x", padx=15, pady=5)
        ctk.CTkLabel(row2, text="Candidat:", width=80).pack(side="left")
        self.candidat_entry = ctk.CTkEntry(row2, placeholder_text="Ex: SARL BTP Martin", width=300)
        self.candidat_entry.pack(side="left", padx=10)

        # Analyse button
        ctk.CTkButton(upload_frame, text="🔍 ANALYSER DOSSIER", command=self.analyze_legal, fg_color=STEAM_GREEN, hover_color="#3d8b3d", height=40, font=("Segoe UI", 13, "bold")).pack(fill="x", padx=15, pady=15)

        # Résultats zone
        self.legal_results_frame = ctk.CTkFrame(self.content, fg_color=STEAM_PANEL, corner_radius=10)
        self.legal_results_frame.pack(fill="both", expand=True)
        ctk.CTkLabel(self.legal_results_frame, text="📋 Résultats apparaîtront ici après analyse", font=("Segoe UI", 12), text_color="gray").pack(expand=True)

    def _display_legal_results(self, dossier):
        # Nettoyer
        for w in self.legal_results_frame.winfo_children():
            w.destroy()

        # KPIs
        kpi_frame = ctk.CTkFrame(self.legal_results_frame, fg_color="transparent")
        kpi_frame.pack(fill="x", padx=15, pady=10)

        kpis = [
            ("Score Conformité", f"{dossier.score_conformite:.0f}%", STEAM_GREEN if dossier.score_conformite >= 80 else STEAM_ORANGE),
            ("Pièces Obligatoires", f"{len([p for p in dossier.pieces if p.type_piece in dossier.PIECES_OBLIGATOIRES])} / {len(dossier.PIECES_OBLIGATOIRES)}", STEAM_ACCENT),
            ("Dossier Complet", "✅ OUI" if dossier.complet else "❌ NON", STEAM_GREEN if dossier.complet else STEAM_RED),
            ("Total Pièces", str(len(dossier.pieces)), STEAM_TEXT),
        ]

        for i, (label, value, color) in enumerate(kpis):
            card = ctk.CTkFrame(kpi_frame, fg_color="#1e3a5c", corner_radius=8)
            card.grid(row=0, column=i, sticky="ew", padx=5)
            kpi_frame.grid_columnconfigure(i, weight=1)
            ctk.CTkLabel(card, text=label, font=("Segoe UI", 10), text_color="gray").pack(pady=(10, 0))
            ctk.CTkLabel(card, text=value, font=("Segoe UI", 18, "bold"), text_color=color).pack(pady=(0, 10))

        # Résumé
        ctk.CTkLabel(self.legal_results_frame, text="📝 Résumé", font=("Segoe UI", 13, "bold"), text_color=STEAM_ACCENT).pack(anchor="w", padx=15, pady=(10, 5))
        resume_box = ctk.CTkTextbox(self.legal_results_frame, height=60, font=("Segoe UI", 10))
        resume_box.pack(fill="x", padx=15, pady=5)
        resume_box.insert("1.0", dossier.resume)
        resume_box.configure(state="disabled")

        # Tableau pièces
        ctk.CTkLabel(self.legal_results_frame, text="📋 Détail par Pièce", font=("Segoe UI", 13, "bold"), text_color=STEAM_ACCENT).pack(anchor="w", padx=15, pady=(10, 5))

        # Treeview style
        tree_frame = ctk.CTkFrame(self.legal_results_frame, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=5)

        columns = ("Fichier", "Type", "Présente", "Conforme", "Pages", "Cachet", "Signature", "Observations")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")
        tree.column("Fichier", width=180, anchor="w")
        tree.column("Observations", width=250, anchor="w")

        # Style treeview
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#1b2838", foreground="#c7d5e0", fieldbackground="#1b2838", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#2a475e", foreground="#66c0f4", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#3d5a7a")])

        for p in dossier.pieces:
            tags = ()
            if not p.conforme and p.type_piece in dossier.PIECES_OBLIGATOIRES:
                tags = ("error",)
            elif p.conforme:
                tags = ("ok",)
            tree.insert("", "end", values=(
                p.nom, p.type_piece, "✅" if p.presente else "❌",
                "✅" if p.conforme else "❌", p.pages_analysees,
                "✅" if p.cachet_detecte else "❌", "✅" if p.signature_detectee else "❌",
                p.observations
            ), tags=tags)

        tree.tag_configure("error", background="#4a1a1a", foreground="#ff6b6b")
        tree.tag_configure("ok", background="#1a3a1a", foreground="#6bff6b")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Pièces manquantes
        presentes = {p.type_piece for p in dossier.pieces}
        manquantes = set(dossier.PIECES_OBLIGATOIRES) - presentes
        if manquantes:
            miss_frame = ctk.CTkFrame(self.legal_results_frame, fg_color="#4a1a1a", corner_radius=8)
            miss_frame.pack(fill="x", padx=15, pady=10)
            ctk.CTkLabel(miss_frame, text="🚨 PIÈCES OBLIGATOIRES MANQUANTES", font=("Segoe UI", 12, "bold"), text_color=STEAM_RED).pack(pady=5)
            ctk.CTkLabel(miss_frame, text=", ".join(sorted(manquantes)), font=("Segoe UI", 11), text_color=STEAM_TEXT, wraplength=800).pack(pady=(0, 10))

        # Validation HITL
        val_frame = ctk.CTkFrame(self.legal_results_frame, fg_color="#1e3a5c", corner_radius=8)
        val_frame.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(val_frame, text="✅ Validation Human-in-the-Loop - Jalon 2", font=("Segoe UI", 13, "bold"), text_color=STEAM_ACCENT).pack(anchor="w", padx=15, pady=10)
        ctk.CTkLabel(val_frame, text="Responsabilité ingénieur : Vérifiez chaque pièce avant validation.", font=("Segoe UI", 10), text_color="gray").pack(anchor="w", padx=15)

        self.legal_notes = ctk.CTkTextbox(val_frame, height=80, font=("Segoe UI", 10))
        self.legal_notes.pack(fill="x", padx=15, pady=5)
        self.legal_notes.insert("1.0", "Observations / Justifications de validation...")

        btn_row = ctk.CTkFrame(val_frame, fg_color="transparent")
        btn_row.pack(fill="x", padx=15, pady=10)
        ctk.CTkButton(btn_row, text="✅ VALIDER JALON 2", command=self.validate_j2, fg_color=STEAM_GREEN, hover_color="#3d8b3d", height=40, font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_row, text="📥 Exporter Rapport", command=self.export_legal, fg_color=STEAM_ACCENT).pack(side="left")

        self.j2_status = ctk.CTkLabel(btn_row, text="🟡 EN ATTENTE DE VALIDATION", font=("Segoe UI", 11, "bold"), text_color=STEAM_ORANGE)
        self.j2_status.pack(side="right")

    # ===== PAGE FINANCIER =====
    def _build_page_financier(self):
        hero = ctk.CTkFrame(self.content, fg_color=STEAM_PANEL, corner_radius=10)
        hero.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(hero, text="💰 Jalon 3 - Analyse Financière (BPDE vs Offres)", font=("Segoe UI", 22, "bold"), text_color=STEAM_ACCENT).pack(pady=15)
        ctk.CTkLabel(hero, text="Recalcul avant-métrés - Détection erreurs arithmétiques - Formule mieux-disant", font=("Segoe UI", 12), text_color=STEAM_TEXT).pack(pady=(0, 15))

        # Upload zone
        upload_frame = ctk.CTkFrame(self.content, fg_color=STEAM_PANEL, corner_radius=10)
        upload_frame.pack(fill="x", pady=(0, 15))
        upload_frame.grid_columnconfigure(0, weight=1)
        upload_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(upload_frame, text="📄 Chargement Documents", font=("Segoe UI", 14, "bold"), text_color=STEAM_ACCENT).grid(row=0, column=0, columnspan=2, sticky="w", padx=15, pady=10)

        # BPDE
        bpde_frame = ctk.CTkFrame(upload_frame, fg_color="#1e3a5c", corner_radius=8)
        bpde_frame.grid(row=1, column=0, sticky="ew", padx=15, pady=5)
        ctk.CTkLabel(bpde_frame, text="📄 BPDE Estimatif (Référence)", font=("Segoe UI", 12, "bold"), text_color=STEAM_ACCENT).pack(anchor="w", padx=10, pady=5)
        row = ctk.CTkFrame(bpde_frame, fg_color="transparent")
        row.pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(row, text="Charger", command=self.load_bpde, fg_color="#2a475e", width=100).pack(side="left")
        self.bpde_label = ctk.CTkLabel(row, text="Aucun fichier", text_color="gray")
        self.bpde_label.pack(side="left", padx=10)

        # Offre
        offer_frame = ctk.CTkFrame(upload_frame, fg_color="#1e3a5c", corner_radius=8)
        offer_frame.grid(row=1, column=1, sticky="ew", padx=15, pady=5)
        ctk.CTkLabel(offer_frame, text="📄 Offre Candidat", font=("Segoe UI", 12, "bold"), text_color=STEAM_ACCENT).pack(anchor="w", padx=10, pady=5)
        row = ctk.CTkFrame(offer_frame, fg_color="transparent")
        row.pack(fill="x", padx=10, pady=5)
        ctk.CTkButton(row, text="Charger", command=self.load_offer, fg_color="#2a475e", width=100).pack(side="left")
        self.offer_label = ctk.CTkLabel(row, text="Aucun fichier", text_color="gray")
        self.offer_label.pack(side="left", padx=10)

        # Analyse
        ctk.CTkButton(upload_frame, text="🔍 ANALYSER OFFRE", command=self.analyze_fin, fg_color=STEAM_GREEN, hover_color="#3d8b3d", height=45, font=("Segoe UI", 13, "bold")).grid(row=2, column=0, columnspan=2, sticky="ew", padx=15, pady=15)

        # Résultats zone
        self.fin_results_frame = ctk.CTkFrame(self.content, fg_color=STEAM_PANEL, corner_radius=10)
        self.fin_results_frame.pack(fill="both", expand=True)
        ctk.CTkLabel(self.fin_results_frame, text="📊 Résultats apparaîtront ici après analyse", font=("Segoe UI", 12), text_color="gray").pack(expand=True)

    def _display_fin_results(self):
        eng = self.math_engine
        # Nettoyer
        for w in self.fin_results_frame.winfo_children():
            w.destroy()

        # KPIs
        kpi_frame = ctk.CTkFrame(self.fin_results_frame, fg_color="transparent")
        kpi_frame.pack(fill="x", padx=15, pady=10)

        kpis = [
            ("Total Estimé", f"{eng.summary.get('total_estime',0):,.2f} €", STEAM_ACCENT),
            ("Total Proposé", f"{eng.summary.get('total_propose',0):,.2f} €", STEAM_ACCENT),
            ("Écart Total", f"{eng.summary.get('ecart_total',0):,.2f} € ({eng.summary.get('ecart_total_pct',0):.2f}%)", STEAM_RED if eng.summary.get('ecart_total',0) > 0 else STEAM_GREEN),
            ("Total Recalculé", f"{eng.summary.get('total_recalcule',0):,.2f} €", STEAM_TEXT),
        ]

        for i, (label, value, color) in enumerate(kpis):
            card = ctk.CTkFrame(kpi_frame, fg_color="#1e3a5c", corner_radius=8)
            card.grid(row=0, column=i, sticky="ew", padx=5)
            kpi_frame.grid_columnconfigure(i, weight=1)
            ctk.CTkLabel(card, text=label, font=("Segoe UI", 10), text_color="gray").pack(pady=(10, 0))
            ctk.CTkLabel(card, text=value, font=("Segoe UI", 16, "bold"), text_color=color).pack(pady=(0, 10))

        kpis2 = [
            ("✅ Conformes", eng.summary.get('conformes', 0), STEAM_GREEN),
            ("⚠️ Écarts Qté", eng.summary.get('ecarts_quantite', 0), STEAM_ORANGE),
            ("💰 Écarts PU", eng.summary.get('ecarts_prix_unitaire', 0), STEAM_ORANGE),
            ("❌ Erreurs Calc.", eng.summary.get('erreurs_calcul', 0), STEAM_RED),
        ]

        for i, (label, value, color) in enumerate(kpis2):
            card = ctk.CTkFrame(kpi_frame, fg_color="#1e3a5c", corner_radius=8)
            card.grid(row=1, column=i, sticky="ew", padx=5, pady=5)
            ctk.CTkLabel(card, text=label, font=("Segoe UI", 10), text_color="gray").pack(pady=(10, 0))
            ctk.CTkLabel(card, text=str(value), font=("Segoe UI", 18, "bold"), text_color=color).pack(pady=(0, 10))

        # Filtres
        filter_frame = ctk.CTkFrame(self.fin_results_frame, fg_color="#1e3a5c", corner_radius=8)
        filter_frame.pack(fill="x", padx=15, pady=10)

        ctk.CTkLabel(filter_frame, text="🔍 Filtres", font=("Segoe UI", 11, "bold"), text_color=STEAM_ACCENT).pack(anchor="w", padx=10, pady=5)

        row = ctk.CTkFrame(filter_frame, fg_color="transparent")
        row.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(row, text="Statut:").pack(side="left", padx=(0, 5))
        df = eng.to_dataframe()
        statuts = ['Tous'] + sorted(df['Statut'].unique().tolist())
        self.statut_combo = ctk.CTkComboBox(row, values=statuts, width=180, command=self.apply_filters)
        self.statut_combo.set("Tous")
        self.statut_combo.pack(side="left", padx=5)

        self.show_errors_var = ctk.BooleanVar()
        ctk.CTkCheckBox(row, text="Erreurs/Écarts seulement", variable=self.show_errors_var, command=self.apply_filters).pack(side="left", padx=20)

        ctk.CTkLabel(row, text="Recherche:").pack(side="left", padx=(20, 5))
        self.search_entry = ctk.CTkEntry(row, placeholder_text="Désignation...", width=200)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", lambda e: self.apply_filters())

        # Tableau
        tree_frame = ctk.CTkFrame(self.fin_results_frame, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=5)

        columns = list(df.columns)
        self.fin_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        for col in columns:
            self.fin_tree.heading(col, text=col)
            self.fin_tree.column(col, width=110, anchor="center")
        self.fin_tree.column("Désignation", width=220, anchor="w")
        self.fin_tree.column("N°", width=60, anchor="center")

        style = ttk.Style()
        style.configure("Treeview", background="#1b2838", foreground="#c7d5e0", fieldbackground="#1b2838", rowheight=26, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#2a475e", foreground="#66c0f4", font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", "#3d5a7a")])

        self._populate_fin_tree(df)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.fin_tree.yview)
        self.fin_tree.configure(yscrollcommand=scrollbar.set)
        self.fin_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Validation HITL
        val_frame = ctk.CTkFrame(self.fin_results_frame, fg_color="#1e3a5c", corner_radius=8)
        val_frame.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(val_frame, text="✅ Validation Human-in-the-Loop - Jalon 3", font=("Segoe UI", 13, "bold"), text_color=STEAM_ACCENT).pack(anchor="w", padx=15, pady=10)
        ctk.CTkLabel(val_frame, text="Responsabilité ingénieur : Vérifiez chaque écart avant validation.", font=("Segoe UI", 10), text_color="gray").pack(anchor="w", padx=15)

        self.fin_notes = ctk.CTkTextbox(val_frame, height=80, font=("Segoe UI", 10))
        self.fin_notes.pack(fill="x", padx=15, pady=5)
        self.fin_notes.insert("1.0", "Observations / Justifications (ex: écart qté 1.1 justifié par métré terrain, erreur calc 1.2 signalée à l'entreprise)...")

        btn_row = ctk.CTkFrame(val_frame, fg_color="transparent")
        btn_row.pack(fill="x", padx=15, pady=10)
        ctk.CTkButton(btn_row, text="✅ VALIDER JALON 3", command=self.validate_j3, fg_color=STEAM_GREEN, hover_color="#3d8b3d", height=40, font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_row, text="📥 Exporter Excel", command=self.export_fin, fg_color=STEAM_ACCENT).pack(side="left", padx=10)
        ctk.CTkButton(btn_row, text="📥 Exporter CSV", command=self.export_fin_csv, fg_color="#2a475e").pack(side="left")

        self.j3_status = ctk.CTkLabel(btn_row, text="🟡 EN ATTENTE DE VALIDATION", font=("Segoe UI", 11, "bold"), text_color=STEAM_ORANGE)
        self.j3_status.pack(side="right")

    def _populate_fin_tree(self, df):
        for item in self.fin_tree.get_children():
            self.fin_tree.delete(item)

        for _, row in df.iterrows():
            statut = row['Statut']
            tags = ()
            if statut == 'ERREUR_CALCUL':
                tags = ("error",)
            elif 'ECART' in statut:
                tags = ("warn",)
            elif statut == 'CONFORME':
                tags = ("ok",)
            elif 'MANQUANTE' in statut or 'SUPPLEMENTAIRE' in statut:
                tags = ("extra",)

            self.fin_tree.insert("", "end", values=list(row), tags=tags)

        self.fin_tree.tag_configure("error", background="#4a1a1a", foreground="#ff6b6b")
        self.fin_tree.tag_configure("warn", background="#3a3a1a", foreground="#ffd93d")
        self.fin_tree.tag_configure("ok", background="#1a3a1a", foreground="#6bff6b")
        self.fin_tree.tag_configure("extra", background="#3a1a3a", foreground="#ff6bff")

    def apply_filters(self, *args):
        if not hasattr(self, 'fin_tree') or self.fin_results is None:
            return
        df = self.math_engine.to_dataframe()

        statut = self.statut_combo.get()
        if statut != 'Tous':
            df = df[df['Statut'] == statut]

        if self.show_errors_var.get():
            df = df[df['Statut'] != 'CONFORME']

        search = self.search_entry.get().lower()
        if search:
            df = df[df['Désignation'].str.lower().str.contains(search)]

        self._populate_fin_tree(df)

    # ===== ACTIONS =====
    def gen_bpde(self):
        create_sample_bpde(settings.upload_dir / "bpde_exemple.xlsx")
        messagebox.showinfo("Succès", "BPDE exemple généré dans data/uploads/")
        self.status_label.configure(text="📄 BPDE exemple créé")

    def gen_offer(self):
        create_sample_offer(settings.upload_dir / "offre_exemple.xlsx", with_errors=True)
        messagebox.showinfo("Succès", "Offre exemple (avec erreurs) générée dans data/uploads/")
        self.status_label.configure(text="📄 Offre exemple créée")

    def open_outputs(self):
        import os
        os.startfile(settings.output_dir)

    def connect_mcp_real(self):
        self.progress.start()
        self.status_label.configure(text="Connexion MCP reels...")

        def run():
            try:
                self.mcp_status = self.orchestrator.connect_all()
                status_text = "MCP: "
                status_text += f"AutoCAD={'OK' if self.orchestrator.available('autocad') else 'OFF'} "
                status_text += f"Revit={'OK' if self.orchestrator.available('revit') else 'OFF'} "
                status_text += f"Covadis={'OK' if self.orchestrator.available('covadis') else 'OFF'}"

                def update():
                    self.mcp_status_label.configure(text=status_text, text_color=STEAM_GREEN if "OK" in status_text else STEAM_ORANGE)
                    self.progress.stop()
                    details = "\n".join(f"{k}: {v}" for k, v in self.mcp_status.items())
                    messagebox.showinfo("MCP Status", details)

                self.after(0, update)
            except Exception as exc:
                def err():
                    self.progress.stop()
                    messagebox.showerror("Erreur MCP", str(exc))
                self.after(0, err)

        threading.Thread(target=run, daemon=True).start()

    def run_concepteur(self):
        prompt = self.concepteur_prompt.get().strip()
        if not prompt:
            messagebox.showwarning("Attention", "Entrez un prompt pour l'agent concepteur")
            return

        self.concepteur_result.delete("1.0", "end")
        self.concepteur_result.insert("end", "Analyse du prompt...\n")
        self.progress.start()
        self.status_label.configure(text="Agent Concepteur: génération en cours...")

        def run():
            try:
                result = self.concepteur_agent.process(prompt)
                status = "Succès" if result.get("success") else "Échec"

                def update():
                    self.concepteur_result.delete("1.0", "end")
                    self.concepteur_result.insert("end", f"Prompt: {prompt}\n")
                    self.concepteur_result.insert("end", f"Status: {status}\n")
                    self.concepteur_result.insert("end", f"Résultat: {json.dumps(result, ensure_ascii=False, indent=2)}\n")
                    self.progress.stop()
                    self.status_label.configure(text=f"Agent Concepteur: {status}")
                    if result.get("success"):
                        messagebox.showinfo("Concepteur", f"Élément créé avec succès.\n{json.dumps(result, ensure_ascii=False, indent=2)}")
                    else:
                        messagebox.showerror("Concepteur", result.get("error", "Erreur inconnue"))

                self.after(0, update)
            except Exception as exc:
                def err():
                    self.progress.stop()
                    self.concepteur_result.insert("end", f"Erreur: {exc}\n")
                    messagebox.showerror("Erreur Concepteur", str(exc))
                self.after(0, err)

        threading.Thread(target=run, daemon=True).start()

    def load_topo_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv"), ("Texte", "*.txt")])
        if path:
            self.topo_label.configure(text=Path(path).name)
            df = pd.read_csv(path)
            self.topo_preview.delete("1.0", "end")
            self.topo_preview.insert("1.0", df.head(20).to_string(index=False))

    def mcp_connect_autocad(self):
        # TODO: implémenter connexion MCP réelle
        messagebox.showinfo("MCP", "Connexion AutoCAD MCP\n\nNécessite AutoCAD ouvert + pyautocad/comtypes installé\n\nVoir src/mcp/autocad_mcp.py et unified_client.py")
        self.status_label.configure(text="🔌 MCP AutoCAD - Voir console pour détails")

    def add_admin_files(self):
        paths = filedialog.askopenfilenames(filetypes=[("Documents", "*.pdf *.jpg *.jpeg *.png *.tiff *.tif")])
        if paths:
            self.admin_files = list(paths)
            self.admin_count_label.configure(text=f"{len(paths)} fichier(s)")
            self.status_label.configure(text=f"📁 {len(paths)} pièce(s) chargée(s)")

    def clear_admin_files(self):
        self.admin_files = []
        self.admin_count_label.configure(text="0 fichier(s)")
        self.legal_results = None
        self.validated_j2 = False
        self.show_page("juridique")

    def analyze_legal(self):
        if not self.admin_files:
            messagebox.showwarning("Attention", "Ajoutez au moins une pièce administrative")
            return

        self.progress.start()
        self.status_label.configure(text="🔍 Analyse juridique en cours...")

        def run():
            try:
                import tempfile
                with tempfile.TemporaryDirectory() as tmpdir:
                    tmp_path = Path(tmpdir)
                    for src in self.admin_files:
                        dst = tmp_path / Path(src).name
                        import shutil
                        shutil.copy2(src, dst)

                    self.legal_results = self.legal_agent.analyze_dossier(tmp_path, self.candidat_entry.get() or "Candidat")

                self.after(0, lambda: self._on_legal_done())
            except Exception as e:
                self.after(0, lambda: self._on_legal_error(e))

        threading.Thread(target=run, daemon=True).start()

    def _on_legal_done(self):
        self.progress.stop()
        self.progress.set(0)
        self._display_legal_results(self.legal_results)
        self.status_label.configure(text="✅ Analyse juridique terminée")

    def _on_legal_error(self, e):
        self.progress.stop()
        messagebox.showerror("Erreur", f"Analyse juridique échouée:\n{e}")
        self.status_label.configure(text="❌ Erreur analyse")

    def validate_j2(self):
        self.validated_j2 = True
        self.j2_status.configure(text="🟢 JALON 2 VALIDÉ", text_color=STEAM_GREEN)
        self.export_legal()
        messagebox.showinfo("Validé", "Jalon 2 validé par l'ingénieur.\nRapport exporté dans data/outputs/")

    def export_legal(self):
        if not self.legal_results:
            return
        import pandas as pd
        df = self.legal_results.to_dataframe()
        output = settings.output_dir / f"rapport_juridique_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Analyse_Pieces', index=False)
            pd.DataFrame([{"Score": self.legal_results.score_conformite, "Complet": self.legal_results.complet, "Resume": self.legal_results.resume, "Notes": self.legal_notes.get("1.0", "end")}]).to_excel(writer, sheet_name='Resume', index=False)
        self.status_label.configure(text=f"📁 Exporté: {output.name}")

    def load_bpde(self):
        path = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx *.xls")])
        if path:
            self.bpde_file = path
            self.bpde_label.configure(text=Path(path).name)

    def load_offer(self):
        path = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx *.xls")])
        if path:
            self.offer_file = path
            self.offer_label.configure(text=Path(path).name)

    def analyze_fin(self):
        if not self.bpde_file or not self.offer_file:
            messagebox.showwarning("Attention", "Chargez le BPDE et l'Offre")
            return

        self.progress.start()
        self.status_label.configure(text="🔍 Analyse financière en cours...")

        def run():
            try:
                bpde_df = self.math_engine.load_bpde(self.bpde_file)
                offer_df = self.math_engine.load_offer(self.offer_file)
                self.fin_results = self.math_engine.compare(bpde_df, offer_df)
                self.validated_j3 = False
                self.after(0, lambda: self._on_fin_done())
            except Exception as e:
                self.after(0, lambda: self._on_fin_error(e))

        threading.Thread(target=run, daemon=True).start()

    def _on_fin_done(self):
        self.progress.stop()
        self.progress.set(0)
        self._display_fin_results()
        self.status_label.configure(text="✅ Analyse financière terminée")

    def _on_fin_error(self, e):
        self.progress.stop()
        messagebox.showerror("Erreur", f"Analyse financière échouée:\n{e}")
        self.status_label.configure(text="❌ Erreur analyse")

    def validate_j3(self):
        self.validated_j3 = True
        self.j3_status.configure(text="🟢 JALON 3 VALIDÉ", text_color=STEAM_GREEN)
        self.export_fin()
        messagebox.showinfo("Validé", "Jalon 3 validé par l'ingénieur.\nRapport exporté dans data/outputs/")

    def export_fin(self):
        if self.fin_results is None:
            return
        output = settings.output_dir / f"rapport_financier_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        self.math_engine.export_excel(output)
        self.status_label.configure(text=f"📁 Exporté: {output.name}")

    def export_fin_csv(self):
        if self.fin_results is None:
            return
        df = self.math_engine.to_dataframe()
        output = settings.output_dir / f"analyse_fin_{pd.Timestamp.now().strftime('%Y%m%d')}.csv"
        df.to_csv(output, index=False, sep=';', encoding='utf-8-sig')
        self.status_label.configure(text=f"📁 CSV exporté: {output.name}")


def main():
    app = SteamStyleApp()
    app.mainloop()


if __name__ == "__main__":
    main()