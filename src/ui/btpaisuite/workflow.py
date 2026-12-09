"""
Page Workflow A → Z - Vue accordéon des étapes du projet
"""
from __future__ import annotations

import customtkinter as ctk

from src.ui.btpaisuite.theme import *
from src.ui.btpaisuite.widgets.common import StatusBadge, KPICard


class WorkflowPage(ctk.CTkFrame):
    """Workflow graphique du projet A → Z en accordéon"""

    STEPS = [
        ("1", "Études préliminaires", "validé", "Ing."),
        ("2", "Collecte documentaire", "validé", "IA"),
        ("3", "Topographie", "validé", "Ing."),
        ("4", "Analyse terrain", "validé", "IA"),
        ("5", "Tracé en plan", "validé", "Ing."),
        ("6", "Profil en long", "validé", "Ing."),
        ("7", "Profil en travers", "en_cours", "Ing."),
        ("8", "Terrassements", "en_attente", "IA"),
        ("9", "Cubatures", "en_attente", "IA"),
        ("10", "Métré", "non_demarre", "—"),
        ("11", "Estimation", "non_demarre", "—"),
        ("12", "Pièces techniques", "non_demarre", "—"),
        ("13", "Appel d'offres", "non_demarre", "—"),
        ("14", "Vérifications", "non_demarre", "—"),
        ("15", "Suivi exécution", "non_demarre", "—"),
        ("16", "Réception", "non_demarre", "—"),
        ("17", "Clôture", "non_demarre", "—"),
    ]

    SUB_SECTIONS = [
        ("Études & Topo", [0,1,2,3]),
        ("Tracé & Profils", [4,5,6]),
        ("Cubatures", [7,8,9]),
        ("Marchés & Devis", [10,11,12,13,14,15,16]),
    ]

    def __init__(self, parent, section: str = "all", **kwargs):
        super().__init__(parent, fg_color=BACKGROUND, **kwargs)
        self.section = section
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, 0))
        ctk.CTkLabel(header, text="Flux de travail", font=(FONT_FAMILY, FONT_SIZE_LG, "bold"), text_color=TEXT_PRIMARY).pack(side="left")
        ctk.CTkLabel(header, text="RN12 — PK 12+000 → 18+500", font=(FONT_FAMILY, FONT_SIZE_BASE), text_color=TEXT_MUTED).pack(side="left", padx=SPACING_SM)

        self.content = ctk.CTkScrollableFrame(self, fg_color=BACKGROUND, corner_radius=0)
        self.content.grid(row=1, column=0, sticky="nsew", padx=SPACING_LG, pady=(0, SPACING_LG))
        self.content.grid_columnconfigure(0, weight=1)

        completed = sum(1 for s in self.STEPS if s[2] == "validé")
        progress = completed / len(self.STEPS)
        prog_frame = ctk.CTkFrame(self.content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        prog_frame.pack(fill="x", pady=(0, SPACING_LG))
        ctk.CTkLabel(prog_frame, text=f"Progression globale: {completed}/{len(self.STEPS)} étapes ({progress*100:.0f}%)", font=(FONT_FAMILY, FONT_SIZE_MD), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_LG, pady=(SPACING_LG, SPACING_SM))
        prog = ctk.CTkProgressBar(prog_frame, progress_color=GREEN)
        prog.set(progress)
        prog.pack(anchor="w", padx=SPACING_LG, pady=(0, SPACING_LG), fill="x", expand=True)

        kpi_row = ctk.CTkFrame(self.content, fg_color="transparent")
        kpi_row.pack(fill="x", pady=(0, SPACING_LG))
        KPICard(kpi_row, title="En cours", value="3", subtitle="Étapes actives", color=ACCENT, icon="🔄").pack(side="left", fill="both", expand=True, padx=(0, SPACING_SM))
        KPICard(kpi_row, title="Validées", value=f"{completed}", subtitle="Étapes terminées", color=GREEN, icon="✅").pack(side="left", fill="both", expand=True, padx=SPACING_SM)
        KPICard(kpi_row, title="En attente", value="7", subtitle="Non démarrées", color=ORANGE, icon="⏳").pack(side="left", fill="both", expand=True, padx=(SPACING_SM, 0))

        # Graph orchestrator
        graph_frame = ctk.CTkFrame(self.content, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        graph_frame.pack(fill="x", pady=(0, SPACING_LG))
        ctk.CTkLabel(graph_frame, text="Graphe d'exécution du workflow", font=(FONT_FAMILY, FONT_SIZE_BASE, "bold"), text_color=TEXT_PRIMARY).pack(anchor="w", padx=SPACING_MD, pady=(SPACING_MD, 0))
        graph_canvas = ctk.CTkCanvas(graph_frame, height=160, bg=SURFACE, highlightthickness=0)
        graph_canvas.pack(fill="x", padx=SPACING_MD, pady=(0, SPACING_MD))

        node_positions = {}
        node_w = 70
        node_h = 36
        cols = 6
        start_x = 30
        start_y = 20
        gap_x = 90
        gap_y = 50

        for idx, (num, label, status, owner) in enumerate(self.STEPS):
            col = idx % cols
            row = idx // cols
            x = start_x + col * gap_x
            y = start_y + row * gap_y
            node_positions[num] = (x, y, x + node_w, y + node_h)

            colors = {"validé": GREEN, "en_cours": ORANGE, "en_attente": PURPLE, "non_demarre": BORDER}
            color = colors.get(status, BORDER)

            graph_canvas.create_rectangle(x, y, x + node_w, y + node_h, fill=color, outline=color, width=2)
            graph_canvas.create_text(x + node_w/2, y + node_h/2, text=num, fill="white", font=(FONT_FAMILY, 9, "bold"))

            if idx < len(self.STEPS) - 1:
                next_idx = idx + 1
                next_col = next_idx % cols
                next_row = next_idx // cols
                nx = start_x + next_col * gap_x + node_w/2
                ny = start_y + next_row * gap_y
                cx = start_x + col * gap_x + node_w/2
                cy = y + node_h
                if next_row == row:
                    graph_canvas.create_line(cx, cy, nx, ny, fill=BORDER, width=2, arrow="last")
                else:
                    graph_canvas.create_line(cx, cy, cx, cy + gap_y/2, fill=BORDER, width=2)
                    graph_canvas.create_line(cx, cy + gap_y/2, nx, ny - gap_y/2, fill=BORDER, width=2, arrow="last")

        # Make nodes clickable
        def on_graph_click(event):
            for num, (x1, y1, x2, y2) in node_positions.items():
                if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                    self._scroll_to_step(int(num))
                    break

        graph_canvas.bind("<Button-1>", on_graph_click)

        # Accordéon par sous-section
        self._step_frames = {}
        self._accordion_sections = []
        for title, indices in self.SUB_SECTIONS:
            section_steps = [self.STEPS[i] for i in indices if i < len(self.STEPS)]
            if not section_steps:
                continue

            acc_frame = ctk.CTkFrame(self.content, fg_color=SURFACE, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
            acc_frame.pack(fill="x", pady=SPACING_SM)

            steps_container = ctk.CTkFrame(acc_frame, fg_color="transparent")
            steps_container.pack(fill="x", padx=SPACING_MD, pady=(0, SPACING_SM))

            section_state = {"expanded": True, "container": steps_container}

            def toggle_section(state=section_state):
                if state["expanded"]:
                    state["container"].pack_forget()
                    state["expanded"] = False
                else:
                    state["container"].pack(fill="x", padx=SPACING_MD, pady=(0, SPACING_SM))
                    state["expanded"] = True

            # Header cliquable
            header_btn = ctk.CTkButton(
                acc_frame,
                text=f"  ▼ {title}  ({len(section_steps)} étapes)",
                fg_color="transparent",
                hover_color=BORDER,
                anchor="w",
                height=36,
                font=(FONT_FAMILY, FONT_SIZE_BASE, "bold"),
                command=toggle_section,
            )
            header_btn.pack(fill="x", padx=SPACING_MD, pady=(SPACING_SM, 0))

            for num, label, status, owner in section_steps:
                row = ctk.CTkFrame(steps_container, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_MD)
                row.pack(fill="x", pady=SPACING_XS)

                ctk.CTkLabel(row, text=f"Étape {num} — {label}", font=(FONT_FAMILY, FONT_SIZE_SM, "bold"), text_color=TEXT_PRIMARY, wraplength=400, anchor="w").pack(side="left", fill="x", expand=True, padx=SPACING_MD, pady=SPACING_SM)

                status_text = status.replace("_", " ").title()
                badge = StatusBadge(row, status="online" if status == "validé" else ("busy" if status == "en_cours" else "offline"), text=status_text)
                badge.pack(side="right", padx=SPACING_SM)

                ctk.CTkLabel(row, text=f"Responsable: {owner}", font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED, anchor="w").pack(side="right", padx=SPACING_SM)

                ctk.CTkButton(row, text="Ouvrir", width=60, height=24, fg_color=ACCENT, hover_color=ACCENT_HOVER, font=(FONT_FAMILY, FONT_SIZE_XS)).pack(side="right", padx=SPACING_SM)
                self._step_frames[num] = row

            self._accordion_sections.append(section_state)

    def _scroll_to_step(self, num):
        if num in self._step_frames:
            frame = self._step_frames[num]
            frame.configure(border_width=2, border_color=ACCENT)
            frame.after(1000, lambda: frame.configure(border_width=0, border_color="transparent"))
            self.content.update_idletasks()
            canvas = self.content._parent_canvas
            frame_root_y = frame.winfo_rooty()
            canvas_root_y = canvas.winfo_rooty()
            y = frame_root_y - canvas_root_y
            bbox = canvas.bbox("all")
            if bbox:
                total_height = bbox[3]
                if total_height > 0:
                    canvas.yview_moveto(y / total_height)
