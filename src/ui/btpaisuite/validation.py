"""
Page Validation - Centre de validation humaine des jalons et actions critiques
Split view: prévisualisation du livrable à gauche, commandes à droite
"""
from __future__ import annotations

import customtkinter as ctk

from src.ui.btpaisuite.theme import *
from src.ui.btpaisuite.widgets.common import StatusBadge


class ValidationPage(ctk.CTkFrame):
    """Centre de validation humaine - Split view preview / actions"""

    VALIDATIONS = [
        {
            "id": 1,
            "title": "Variante tracé PK 12+000 → 18+500",
            "agent": "Agent Tracé Routier",
            "action": "Générée",
            "status": "warning",
            "preview_type": "tracé",
            "changes": [
                "Évitement de la zone rocheuse au PK 14+200",
                "Réduction des remblais de 12%",
                "Rayon minimum de courbure : 250 m",
                "Dévers max : 2.5%",
            ],
        },
        {
            "id": 2,
            "title": "Profil en travers lot 3",
            "agent": "Agent Profil",
            "action": "Généré",
            "status": "warning",
            "preview_type": "profil",
            "changes": [
                "Largeur de chaussée : 7.00 m",
                "Talus 3/2 - revêtement bitumineux",
                "Déblais max : 2.80 m",
            ],
        },
        {
            "id": 3,
            "title": "Cubatures terrassement",
            "agent": "Agent Cubatures",
            "action": "Calculé",
            "status": "success",
            "preview_type": "cubature",
            "changes": [
                "Volume déblais : 145 000 m³",
                "Volume remblais : 98 000 m³",
                "Déficit : 47 000 m³",
            ],
        },
        {
            "id": 4,
            "title": "Plan de nivellement",
            "agent": "Agent Topo",
            "action": "Généré",
            "status": "warning",
            "preview_type": "topo",
            "changes": [
                "4 512 points topographiques intégrés",
                "Précision altimétrique : ±2 cm",
            ],
        },
        {
            "id": 5,
            "title": "Note de calcul DQE",
            "agent": "Agent Métré",
            "action": "Calculé",
            "status": "success",
            "preview_type": "dqe",
            "changes": [
                "124 postes de prix",
                "Montant total estimé : 18.4 MAD HT",
            ],
        },
    ]

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=BACKGROUND, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, 0))
        ctk.CTkLabel(header, text="Validation & Jalons", font=(FONT_FAMILY, FONT_SIZE_LG, "bold"), text_color=TEXT_PRIMARY).pack(side="left")
        ctk.CTkLabel(header, text="Validation humaine requise", font=(FONT_FAMILY, FONT_SIZE_SM), text_color=TEXT_SECONDARY).pack(side="left", padx=SPACING_SM)

        kpi_row = ctk.CTkFrame(self, fg_color="transparent")
        kpi_row.grid(row=1, column=0, sticky="ew", padx=SPACING_LG, pady=(0, SPACING_MD))
        from src.ui.btpaisuite.widgets.common import KPICard
        KPICard(kpi_row, title="En attente", value="2", subtitle="Validations requises", color=ORANGE, icon="⏳").pack(side="left", fill="both", expand=True, padx=(0, SPACING_SM))
        KPICard(kpi_row, title="Aujourd'hui", value="5", subtitle="Validées", color=GREEN, icon="✅").pack(side="left", fill="both", expand=True, padx=SPACING_SM)
        KPICard(kpi_row, title="Total", value="12", subtitle="Ce mois", color=ACCENT, icon="📊").pack(side="left", fill="both", expand=True, padx=(SPACING_SM, 0))

        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=2, column=0, sticky="nsew", padx=SPACING_LG, pady=(0, SPACING_LG))
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=0)
        content.grid_rowconfigure(0, weight=1)

        list_frame = ctk.CTkScrollableFrame(content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        list_frame.grid(row=0, column=0, sticky="nsew", padx=(0, SPACING_SM))

        self._validation_frames = {}
        for v in self.VALIDATIONS:
            card = self._build_validation_card(list_frame, v)
            card.pack(fill="x", pady=SPACING_SM)
            self._validation_frames[v["id"]] = card

        detail_frame = ctk.CTkFrame(content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        detail_frame.grid(row=0, column=1, sticky="nsew", padx=(SPACING_SM, 0))
        detail_frame.grid_rowconfigure(1, weight=1)
        detail_frame.grid_columnconfigure(0, weight=1)

        self.detail_header = ctk.CTkFrame(detail_frame, fg_color="transparent")
        self.detail_header.grid(row=0, column=0, sticky="ew", padx=SPACING_MD, pady=(SPACING_MD, 0))

        self.detail_preview = ctk.CTkCanvas(detail_frame, height=220, bg=SURFACE_ELEVATED, highlightthickness=0)
        self.detail_preview.grid(row=1, column=0, sticky="nsew", padx=SPACING_MD, pady=SPACING_MD)

        self.detail_actions = ctk.CTkFrame(detail_frame, fg_color="transparent")
        self.detail_actions.grid(row=2, column=0, sticky="ew", padx=SPACING_MD, pady=(0, SPACING_MD))

        self._selected_id = None
        self._show_detail(self.VALIDATIONS[0])

    def _build_validation_card(self, parent, v):
        card = ctk.CTkFrame(parent, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
        card.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=SPACING_MD, pady=(SPACING_MD, 0))
        ctk.CTkLabel(top, text=v["title"], font=(FONT_FAMILY, FONT_SIZE_BASE, "bold"), text_color=TEXT_PRIMARY, anchor="w", wraplength=500).pack(side="left", fill="x", expand=True)
        StatusBadge(top, status="online" if v["status"] == "success" else "busy", text="Validé" if v["status"] == "success" else "En attente").pack(side="right")

        ctk.CTkLabel(card, text=f"{v['agent']} • Action: {v['action']}", font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED, anchor="w").pack(anchor="w", padx=SPACING_MD, pady=(0, SPACING_SM))

        preview = ctk.CTkCanvas(card, height=50, bg=SURFACE, highlightthickness=0)
        preview.pack(fill="x", padx=SPACING_MD, pady=(0, SPACING_SM))
        self._draw_preview(preview, v["preview_type"])

        def select():
            self._selected_id = v["id"]
            for fid, frame in self._validation_frames.items():
                frame.configure(border_color=BORDER if fid != v["id"] else ACCENT)
            self._show_detail(v)

        ctk.CTkButton(card, text="Voir détails", font=(FONT_FAMILY, FONT_SIZE_XS), fg_color=ACCENT, hover_color=ACCENT_HOVER, width=100, height=26, corner_radius=RADIUS_SM, command=select).pack(anchor="e", padx=SPACING_MD, pady=(0, SPACING_MD))

        return card

    def _show_detail(self, v):
        for child in self.detail_header.winfo_children():
            child.destroy()
        ctk.CTkLabel(self.detail_header, text=v["title"], font=(FONT_FAMILY, FONT_SIZE_BASE, "bold"), text_color=TEXT_PRIMARY, anchor="w", wraplength=280).pack(side="left", fill="x", expand=True)
        StatusBadge(self.detail_header, status="online" if v["status"] == "success" else "busy", text="Validé" if v["status"] == "success" else "Validation requise").pack(side="right")

        self.detail_preview.delete("all")
        self._draw_preview(self.detail_preview, v["preview_type"], centered=True)

        for child in self.detail_actions.winfo_children():
            child.destroy()

        changes = ctk.CTkFrame(self.detail_actions, fg_color="transparent")
        changes.pack(fill="x", pady=(0, SPACING_SM))
        ctk.CTkLabel(changes, text="Modifications détectées :", font=(FONT_FAMILY, FONT_SIZE_XS, "bold"), text_color=TEXT_SECONDARY, anchor="w").pack(fill="x")
        for change in v.get("changes", []):
            ctk.CTkLabel(changes, text=f"• {change}", font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_SECONDARY, anchor="w", wraplength=280).pack(fill="x")

        btns = ctk.CTkFrame(self.detail_actions, fg_color="transparent")
        btns.pack(fill="x")
        ctk.CTkButton(btns, text="Valider le tracé", fg_color=GREEN, hover_color=GREEN_BG, height=32, font=(FONT_FAMILY, FONT_SIZE_SM)).pack(side="left", fill="x", expand=True, padx=(0, SPACING_XS))
        ctk.CTkButton(btns, text="Demander modification", fg_color=ORANGE, hover_color=ORANGE_BG, height=32, font=(FONT_FAMILY, FONT_SIZE_SM)).pack(side="left", fill="x", expand=True, padx=SPACING_XS)
        ctk.CTkButton(btns, text="Rejeter", fg_color=RED, hover_color=RED_BG, height=32, font=(FONT_FAMILY, FONT_SIZE_SM)).pack(side="left", fill="x", expand=True, padx=(SPACING_XS, 0))

    def _draw_preview(self, canvas, preview_type, centered=False):
        canvas.delete("all")
        canvas.update_idletasks()
        w = canvas.winfo_width() or 400
        h = canvas.winfo_height() or 60
        if w < 10 or h < 10:
            canvas.after(50, lambda: self._draw_preview(canvas, preview_type, centered))
            return

        if preview_type == "tracé":
            canvas.create_line(20, h/2, w-20, h/2, fill=GREEN, width=2)
            canvas.create_text(w/2, h/2-10, text="Aperçu tracé routier", fill=TEXT_SECONDARY, font=(FONT_FAMILY, 10))
        elif preview_type == "profil":
            canvas.create_rectangle(40, 20, w-40, h-20, outline=PURPLE, width=2)
            canvas.create_line(40, h/2, w-40, h/2, fill=PURPLE, width=2)
            canvas.create_text(w/2, 10, text="Profil en travers", fill=TEXT_PRIMARY, font=(FONT_FAMILY, 10))
        elif preview_type == "cubature":
            canvas.create_rectangle(20, 20, 80, h-20, fill=SURFACE_ELEVATED, outline=BORDER)
            canvas.create_rectangle(100, 30, 160, h-30, fill=SURFACE_ELEVATED, outline=BORDER)
            canvas.create_text(w/2, h/2, text="Cubatures", fill=TEXT_SECONDARY, font=(FONT_FAMILY, 10))
        elif preview_type == "topo":
            for i in range(5):
                x = 40 + i * 60
                canvas.create_oval(x-4, h/2-4, x+4, h/2+4, fill=ORANGE, outline=ORANGE)
            canvas.create_text(w/2, 10, text="Points topographiques", fill=TEXT_PRIMARY, font=(FONT_FAMILY, 10))
        elif preview_type == "dqe":
            canvas.create_rectangle(20, 20, 120, h-20, fill=SURFACE_ELEVATED, outline=BORDER)
            canvas.create_text(70, h/2, text="Tableau DQE", fill=TEXT_SECONDARY, font=(FONT_FAMILY, 10))
