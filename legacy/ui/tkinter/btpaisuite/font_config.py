"""
Configuration police d'écriture - Inter avec fallback
"""
from __future__ import annotations

import os
import customtkinter as ctk


def get_font_family() -> str:
    """Retourne la famille de police à utiliser (Inter si disponible, sinon fallback)"""
    font_path = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts", "Inter-Regular.ttf")
    font_path = os.path.abspath(font_path)
    if os.path.exists(font_path):
        try:
            ctk.FontManager.load_font(font_path)
        except Exception:
            pass
    # Inter variable font n'est pas toujours reconnu par tkinter, fallback propre
    return "Segoe UI"


FONT_FAMILY = get_font_family()
