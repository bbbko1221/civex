"""
Widget Viewer 2D/3D - Split view avec carte satellite 2D et rendu 3D canvas,
toolbar flottante glassmorphism.
"""
from __future__ import annotations

import math
import tempfile
import os
import webbrowser
import atexit
from pathlib import Path

import customtkinter as ctk

from src.ui.btpaisuite.theme import *

try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    from mpl_toolkits.mplot3d import Axes3D
    _MATPLOTLIB_AVAILABLE = True
except Exception:
    _MATPLOTLIB_AVAILABLE = False


class MapViewer(ctk.CTkFrame):
    """Viewer 2D/3D split avec carte satellite et toolbar flottante"""

    def __init__(self, parent, project_name: str = "RN12 — Aménagement PK 12+000 → 18+500", **kwargs):
        super().__init__(parent, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER, **kwargs)

        self.project_name = project_name
        self._map_html = None
        self._pil_image = None
        self._photo = None
        self._anim_id = None
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Container principal
        self.map_container = ctk.CTkFrame(self, fg_color=BACKGROUND, corner_radius=RADIUS_MD)
        self.map_container.grid(row=0, column=0, sticky="nsew", padx=SPACING_LG, pady=(0, SPACING_LG))
        self.map_container.grid_columnconfigure(0, weight=1)
        self.map_container.grid_columnconfigure(1, weight=1)
        self.map_container.grid_rowconfigure(0, weight=1)

        # Vue 2D Satellite
        self.frame_2d = ctk.CTkFrame(self.map_container, fg_color=BACKGROUND, corner_radius=0)
        self.frame_2d.grid(row=0, column=0, sticky="nsew", padx=(0, 1), pady=0)
        self.frame_2d.grid_columnconfigure(0, weight=1)
        self.frame_2d.grid_rowconfigure(0, weight=1)

        # Vue 3D Canvas
        self.frame_3d = ctk.CTkFrame(self.map_container, fg_color=BACKGROUND, corner_radius=0)
        self.frame_3d.grid(row=0, column=1, sticky="nsew", padx=(1, 0), pady=0)
        self.frame_3d.grid_columnconfigure(0, weight=1)
        self.frame_3d.grid_rowconfigure(0, weight=1)

        # Labels de vue
        lbl_2d = ctk.CTkLabel(self.frame_2d, text="2D  Satellite", font=(FONT_FAMILY, FONT_SIZE_XS, "bold"), text_color=TEXT_MUTED, fg_color="transparent")
        lbl_2d.place(relx=0.02, rely=0.02, anchor="nw")
        lbl_3d = ctk.CTkLabel(self.frame_3d, text="3D  Vue terrain", font=(FONT_FAMILY, FONT_SIZE_XS, "bold"), text_color=TEXT_MUTED, fg_color="transparent")
        lbl_3d.place(relx=0.02, rely=0.02, anchor="nw")

        # Initialiser les vues
        self._setup_satellite_view()
        self._setup_3d_view()
        self._setup_floating_toolbar()

        self.after(200, self._post_init)

    def _setup_satellite_view(self):
        try:
            from tkintermapview import TkinterMapView

            self.map_widget = TkinterMapView(
                self.frame_2d,
                corner_radius=0,
                bg_color=BACKGROUND,
            )
            self.map_widget.pack(fill="both", expand=True)

            self.map_widget.set_tile_server("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", max_zoom=19)

            self.map_widget.set_position(29.40, -10.14)
            self.map_widget.set_zoom(14)

            route_coords = [
                (29.38, -10.16),
                (29.39, -10.15),
                (29.40, -10.14),
                (29.41, -10.13),
                (29.42, -10.12),
            ]

            self.map_widget.set_path(route_coords, color="#10B981", width=4)

            for i, (lat, lon) in enumerate(route_coords):
                self.map_widget.set_marker(lat, lon, text=f"P{i+1}", marker_color_circle="#F59E0B", marker_color_outside="#F59E0B")

            self.map_widget.set_marker(route_coords[0][0], route_coords[0][1], text="Début PK 12+000", marker_color_circle="#10B981", marker_color_outside="#10B981")
            self.map_widget.set_marker(route_coords[-1][0], route_coords[-1][1], text="Fin PK 18+500", marker_color_circle="#EF4444", marker_color_outside="#EF4444")

            self.map_widget.add_right_click_menu_command(label="Mesurer distance", command=self._measure_distance, pass_coords=True)
            self.map_widget.add_right_click_menu_command(label="Ajouter point", command=self._add_point, pass_coords=True)

            self.frame_2d.bind("<Configure>", self._on_frame_2d_resize)
            self._setup_folium()
        except Exception:
            self._draw_tech_map_2d()

    def _on_frame_2d_resize(self, event):
        if hasattr(self, 'map_widget'):
            self.map_widget.update_idletasks()
            if hasattr(self.map_widget, 'canvas'):
                self.map_widget.canvas.configure(width=event.width, height=event.height)
            elif hasattr(self.map_widget, 'map_widget'):
                try:
                    self.map_widget.map_widget.configure(width=event.width, height=event.height)
                except Exception:
                    pass

    def _measure_distance(self, coords):
        pass

    def _add_point(self, coords):
        lat, lon = coords
        if hasattr(self, 'map_widget'):
            self.map_widget.set_marker(lat, lon, text="Nouveau", marker_color_circle="#2563EB", marker_color_outside="#2563EB")

    def _setup_folium(self):
        try:
            import folium

            m = folium.Map(
                location=[29.3833, -10.1667],
                zoom_start=13,
                tiles="Esri.WorldImagery",
                control_scale=True,
            )

            route_coords = [
                [29.38, -10.16],
                [29.39, -10.15],
                [29.40, -10.14],
                [29.41, -10.13],
                [29.42, -10.12],
            ]
            folium.PolyLine(route_coords, color="#10B981", weight=4, opacity=0.8, popup="RN12 - Tracé en cours").add_to(m)
            for i, (lat, lon) in enumerate(route_coords):
                folium.CircleMarker(location=[lat + 0.01, lon + 0.01], radius=5, color="#F59E0B", fill=True, fill_color="#F59E0B", popup=f"Point topo P{i+1}").add_to(m)
            folium.Marker(location=route_coords[0], popup="Début PK 12+000", icon=folium.Icon(color="green", icon="play")).add_to(m)
            folium.Marker(location=route_coords[-1], popup="Fin PK 18+500", icon=folium.Icon(color="red", icon="stop")).add_to(m)

            tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False, encoding="utf-8")
            m.save(tmp.name)
            tmp.close()
            self._map_html = tmp.name
            atexit.register(lambda p=tmp.name: os.path.exists(p) and os.unlink(p))
        except ImportError:
            pass

    def _open_map(self):
        if self._map_html and os.path.exists(self._map_html):
            webbrowser.open(Path(self._map_html).as_uri())

    def _draw_tech_map_2d(self):
        canvas = ctk.CTkCanvas(self.frame_2d, bg=BACKGROUND, highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        def draw():
            canvas.delete("all")
            canvas.update_idletasks()
            w = canvas.winfo_width() or 400
            h = canvas.winfo_height() or 300
            if w < 10 or h < 10:
                canvas.after(50, draw)
                return

            for x in range(0, w, 30):
                canvas.create_line(x, 0, x, h, fill=BORDER_SUBTLE, width=1)
            for y in range(0, h, 30):
                canvas.create_line(0, y, w, y, fill=BORDER_SUBTLE, width=1)

            canvas.create_line(40, h - 40, w - 40, h - 40, fill=ACCENT, width=2, arrow="last")
            canvas.create_line(40, h - 40, 40, 40, fill=ACCENT, width=2, arrow="last")

            pts = [40, h-40, 140, h-100, 240, h-160, 340, h-120, 440, h-140, 540, h-100, 640, h-80]
            canvas.create_line(*pts, fill=GREEN, width=3, smooth=True, splinesteps=36)

            for i in range(5):
                x = 100 + i * 90
                y = h - 60 - i * 30
                canvas.create_oval(x-4, y-4, x+4, y+4, fill=ORANGE, outline=ORANGE)
                canvas.create_text(x, y-10, text=f"P{i+1}", fill=TEXT_SECONDARY, font=(FONT_FAMILY, 9))

            cx, cy = w - 100, h - 100
            canvas.create_rectangle(cx - 50, cy - 20, cx + 50, cy + 20, outline=PURPLE, width=1)
            canvas.create_line(cx - 40, cy, cx + 40, cy, fill=PURPLE, width=1)
            canvas.create_text(cx, cy - 28, text="Profil en travers", fill=TEXT_PRIMARY, font=(FONT_FAMILY, 9))

            canvas.create_rectangle(15, 15, 140, 75, fill=SURFACE_ELEVATED, outline=BORDER, width=1)
            canvas.create_text(25, 30, text="Légende", fill=TEXT_PRIMARY, font=(FONT_FAMILY, FONT_SIZE_SM, "bold"), anchor="w")
            canvas.create_line(25, 46, 45, 46, fill=GREEN, width=2)
            canvas.create_text(55, 46, text="Axe projet", fill=TEXT_SECONDARY, font=(FONT_FAMILY, 9), anchor="w")
            canvas.create_oval(36, 62, 42, 68, fill=ORANGE, outline=ORANGE)
            canvas.create_text(55, 65, text="Points topo", fill=TEXT_SECONDARY, font=(FONT_FAMILY, 9), anchor="w")

        draw()
        self.frame_2d.bind("<Configure>", lambda e: canvas.after_idle(draw), add="+")

    def _setup_3d_view(self):
        if not _MATPLOTLIB_AVAILABLE:
            self._build_3d_fallback()
            return

        self._azim = -45
        self._elev = 25
        self._drag_start = None

        self.fig_3d = Figure(figsize=(6, 4), dpi=100, facecolor=BACKGROUND)
        self.ax_3d = self.fig_3d.add_subplot(111, projection="3d")

        self.ax_3d.set_facecolor(BACKGROUND)
        self.ax_3d.grid(False)
        self.ax_3d.set_title("Vue terrain", color=TEXT_SECONDARY, fontsize=10, pad=10)

        self.ax_3d.set_xlabel("")
        self.ax_3d.set_ylabel("")
        self.ax_3d.set_zlabel("")

        self.ax_3d.set_xticks([])
        self.ax_3d.set_yticks([])
        self.ax_3d.set_zticks([])

        try:
            for pane in [self.ax_3d.xaxis.pane, self.ax_3d.yaxis.pane, self.ax_3d.zaxis.pane]:
                pane.set_visible(False)
            self.ax_3d.grid(False)
        except Exception:
            pass

        self.ax_3d.set_box_aspect([1.0, 1.0, 0.25])
        self.ax_3d.view_init(elev=20, azim=-45)

        self._plot_3d_terrain()
        self._plot_3d_route()

        self.canvas_3d = FigureCanvasTkAgg(self.fig_3d, master=self.frame_3d)
        self.canvas_3d.get_tk_widget().pack(fill="both", expand=True)
        self.canvas_3d.mpl_connect("button_press_event", self._on_3d_click)
        self.canvas_3d.mpl_connect("motion_notify_event", self._on_3d_drag)

        self._draw_3d_compass()

        self.frame_3d.bind("<Configure>", self._on_frame_3d_resize)

    def _draw_3d_compass(self):
        try:
            compass = ctk.CTkFrame(self.frame_3d, fg_color=SURFACE_ELEVATED, corner_radius=RADIUS_MD, border_width=1, border_color=BORDER)
            compass.place(relx=1.0, rely=0.0, anchor="ne", x=-SPACING_MD, y=SPACING_MD)

            ctk.CTkLabel(compass, text="N", font=(FONT_FAMILY, FONT_SIZE_XS, "bold"), text_color=TEXT_PRIMARY, width=22, height=22, fg_color=ACCENT, corner_radius=11).pack(side="top", pady=2)
            ctk.CTkLabel(compass, text="W", font=(FONT_FAMILY, FONT_SIZE_XS, "bold"), text_color=TEXT_SECONDARY, width=22, height=22).pack(side="left", padx=2)
            ctk.CTkLabel(compass, text="E", font=(FONT_FAMILY, FONT_SIZE_XS, "bold"), text_color=TEXT_SECONDARY, width=22, height=22).pack(side="right", padx=2)
            ctk.CTkLabel(compass, text="S", font=(FONT_FAMILY, FONT_SIZE_XS, "bold"), text_color=TEXT_SECONDARY, width=22, height=22).pack(side="bottom", pady=2)
            ctk.CTkLabel(compass, text="TOP", font=(FONT_FAMILY, FONT_SIZE_XS), text_color=TEXT_MUTED).pack(side="bottom", pady=(0, 4))
        except Exception:
            pass

    def _plot_3d_terrain(self):
        ax = self.ax_3d
        import numpy as np

        x = np.linspace(-3, 3, 50)
        y = np.linspace(0, 6, 50)
        X, Y = np.meshgrid(x, y)
        Z = 0.08 * np.sin(X * 1.8) * np.cos(Y * 1.1) + 0.03 * Y

        surf = ax.plot_surface(
            X, Y, Z,
            cmap="terrain",
            alpha=0.9,
            linewidth=0,
            antialiased=True,
            rcount=25,
            ccount=25,
        )
        ax.set_zlim(0, 4.0)

        try:
            from matplotlib.colors import LightSource
            ls = LightSource(azdeg=315, altdeg=45)
            rgba = ls.shade(Z, cmap="terrain", blend_mode="soft", vert_exag=1.2)
            ax.plot_surface(X, Y, Z, facecolors=rgba, linewidth=0, antialiased=True, alpha=1.0, zorder=0)
        except Exception:
            pass

    def _plot_3d_route(self):
        import numpy as np
        ax = self.ax_3d

        t = np.linspace(0, 1, 80)
        x = -3 + 6 * t
        y = 6 * t
        z = 0.15 + 0.06 * np.sin(t * 5) + 0.025 * y
        z = np.clip(z, 0.1, 3.8)

        ax.plot3D(x, y, z, color=GREEN, linewidth=5, label="RN12", zorder=5)

        topo_idx = [0, 12, 24, 36, 48, 60, 79]
        labels = ["Début\nPK 12+000", "P1", "P2", "P3", "P4", "P5", "Fin\nPK 18+500"]
        colors = [GREEN, ORANGE, ORANGE, ORANGE, ORANGE, ORANGE, RED]
        markers = ["^", "o", "o", "o", "o", "o", "v"]

        for idx, label, color, marker in zip(topo_idx, labels, colors, markers):
            ax.scatter(x[idx], y[idx], z[idx], color=color, s=70, marker=marker, zorder=10, edgecolors="white", linewidths=0.5)
            ax.text(x[idx], y[idx], z[idx] + 0.25, label, color="white", fontsize=7, ha="center", va="bottom", fontweight="bold", zorder=11, bbox=dict(boxstyle="round,pad=0.3", facecolor="#00000088", edgecolor="none"))

        ax.view_init(elev=self._elev, azim=self._azim)

    def _on_3d_click(self, event):
        if event.button == 1:
            self._drag_start = (event.x, event.y, self._azim, self._elev)

    def _on_3d_drag(self, event):
        if self._drag_start is None or event.xdata is None:
            return
        x0, y0, az0, el0 = self._drag_start
        dx = event.x - x0
        dy = event.y - y0
        self._azim = az0 - dx * 0.3
        self._elev = max(min(el0 + dy * 0.3, 85), 5)
        self.ax_3d.view_init(elev=self._elev, azim=self._azim)
        self.canvas_3d.draw_idle()

    def _on_frame_3d_resize(self, event):
        if hasattr(self, 'canvas_3d') and event.width > 0 and event.height > 0:
            try:
                self.fig_3d.set_size_inches(event.width / 100, event.height / 100, forward=True)
                self.canvas_3d.draw_idle()
            except Exception:
                pass

    def _build_3d_fallback(self):
        canvas = ctk.CTkCanvas(self.frame_3d, bg=BACKGROUND, highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        def draw():
            canvas.delete("all")
            canvas.update_idletasks()
            w = canvas.winfo_width() or 300
            h = canvas.winfo_height() or 300
            if w < 10 or h < 10:
                canvas.after(50, draw)
                return

            canvas.create_text(w / 2, h / 2, text="3D indisponible\nInstallez matplotlib", fill=TEXT_SECONDARY, font=(FONT_FAMILY, 11), justify="center")

        draw()

    def _setup_floating_toolbar(self):
        """Toolbar flottante style glassmorphism"""
        toolbar = ctk.CTkFrame(
            self.map_container,
            fg_color=SURFACE_ELEVATED,
            corner_radius=RADIUS_MD,
            border_width=1,
            border_color=BORDER,
        )
        toolbar.place(relx=0.5, rely=1.0, anchor="s", y=-SPACING_LG)

        inner = ctk.CTkFrame(toolbar, fg_color="transparent")
        inner.pack(padx=SPACING_SM, pady=SPACING_SM)

        tools = [
            ("↖", "Navigation"),
            ("✋", "Déplacer"),
            ("📏", "Mesurer"),
            ("📐", "Angle"),
            ("📊", "Coupe"),
            ("🎯", "Point"),
            ("📷", "Capture"),
            ("💾", "Sauver"),
            ("⚙️", "Paramètres"),
        ]

        for icon, tooltip in tools:
            btn = ctk.CTkButton(
                inner,
                text=icon,
                width=28,
                height=28,
                fg_color="transparent",
                hover_color=BORDER,
                font=(FONT_FAMILY, 12),
                corner_radius=RADIUS_SM,
                command=lambda t=tooltip: self._on_tool(t),
            )
            btn.pack(side="left", padx=1)

        nav_btn = ctk.CTkButton(
            inner,
            text="Navigateur",
            fg_color=SURFACE,
            hover_color=BORDER,
            width=90,
            height=28,
            font=(FONT_FAMILY, FONT_SIZE_XS),
            corner_radius=RADIUS_MD,
            border_width=1,
            border_color=BORDER,
            command=self._open_map,
        )
        nav_btn.pack(side="left", padx=(SPACING_SM, 0))

        toolbar.tkraise()

    def _on_tool(self, tool):
        self._set_status(f"Outil: {tool}")

    def _set_status(self, msg: str):
        widget = self
        while widget is not None:
            if hasattr(widget, "statusbar"):
                widget.statusbar.set_message(msg)
                return
            widget = widget.master

    def _post_init(self):
        try:
            if hasattr(self, 'map_widget') and self.map_widget is not None:
                self.map_widget.update_idletasks()
        except Exception:
            pass
        try:
            if hasattr(self, 'canvas_3d') and self.canvas_3d is not None:
                self.canvas_3d.draw_idle()
        except Exception:
            pass
        try:
            if hasattr(self, 'frame_2d'):
                w = self.frame_2d.winfo_width()
                h = self.frame_2d.winfo_height()
                if w > 10 and h > 10:
                    self.frame_2d.event_generate("<Configure>", width=w, height=h)
        except Exception:
            pass

    def destroy(self):
        if hasattr(self, "_anim_id") and self._anim_id:
            self.after_cancel(self._anim_id)
        super().destroy()
