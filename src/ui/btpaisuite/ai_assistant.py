"""
Page Assistant IA - Interface de l'AI Engineer
IA optionnelle via OpenRouter, sinon mode dégradé local
"""
from __future__ import annotations

import customtkinter as ctk

from src.ui.btpaisuite.theme import *
from src.ui.btpaisuite.services import services


class AIAssistantPage(ctk.CTkFrame):
    """Page Assistant IA permanente"""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=BACKGROUND, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=SPACING_LG, pady=(SPACING_LG, 0))
        ctk.CTkLabel(header, text="AI Engineer", font=(FONT_FAMILY, FONT_SIZE_LG, "bold"), text_color=TEXT_PRIMARY).pack(side="left")
        mode = "Connecté" if services.is_connected("openrouter") else "Mode Local"
        color = GREEN if services.is_connected("openrouter") else ORANGE
        self.mode_badge = ctk.CTkLabel(header, text=mode, font=(FONT_FAMILY, FONT_SIZE_SM), text_color=color)
        self.mode_badge.pack(side="left", padx=SPACING_SM)

        chat_frame = ctk.CTkFrame(self, fg_color=SURFACE, corner_radius=RADIUS_LG, border_width=1, border_color=BORDER)
        chat_frame.grid(row=1, column=0, sticky="nsew", padx=SPACING_LG, pady=(0, SPACING_LG))
        chat_frame.grid_columnconfigure(0, weight=1)
        chat_frame.grid_rowconfigure(0, weight=1)

        self.chat_history = ctk.CTkTextbox(chat_frame, font=(FONT_FAMILY, FONT_SIZE_BASE), fg_color=SURFACE_ELEVATED, border_color=BORDER, border_width=1, wrap="word")
        self.chat_history.grid(row=0, column=0, sticky="nsew", padx=SPACING_MD, pady=SPACING_MD)
        self.chat_history.insert("1.0", "IA: Bonjour, je suis AI Engineer.\n"
                                         "Je peux vous aider à piloter votre projet BTP de A à Z.\n"
                                         "Que souhaitez-vous faire ?\n\n"
                                         "Exemples de missions :\n"
                                         "• Analyser le dossier topographique\n"
                                         "• Générer un tracé routier\n"
                                         "• Calculer les cubatures\n"
                                         "• Préparer le DQE\n"
                                         "• Vérifier la conformité des pièces\n\n")
        self.chat_history.configure(state="disabled")

        input_frame = ctk.CTkFrame(chat_frame, fg_color="transparent")
        input_frame.grid(row=1, column=0, sticky="ew", padx=SPACING_MD, pady=(0, SPACING_MD))
        input_frame.grid_columnconfigure(0, weight=1)

        self.chat_input = ctk.CTkEntry(input_frame, placeholder_text="Décrivez votre mission...", font=(FONT_FAMILY, FONT_SIZE_BASE), height=38)
        self.chat_input.grid(row=0, column=0, sticky="ew", padx=(0, SPACING_SM))
        self.chat_input.bind("<Return>", lambda e: self.send_message())

        ctk.CTkButton(input_frame, text="Envoyer ➤", width=100, height=38, fg_color=ACCENT, hover_color=ACCENT_HOVER, font=(FONT_FAMILY, FONT_SIZE_BASE, "bold"), command=self.send_message).grid(row=0, column=1)

        actions = ctk.CTkFrame(self, fg_color="transparent")
        actions.grid(row=2, column=0, sticky="ew", padx=SPACING_LG, pady=(0, SPACING_LG))
        for action in ["📊 Analyser topo", "📐 Générer tracé", "📏 Calculer cubatures", "📄 Générer DQE", "✅ Vérifier conformité"]:
            ctk.CTkButton(actions, text=action, fg_color=SURFACE, hover_color=BORDER, font=(FONT_FAMILY, FONT_SIZE_SM), height=32, command=lambda a=action: self._quick_action(a)).pack(side="left", padx=SPACING_SM)

    def send_message(self):
        msg = self.chat_input.get().strip()
        if not msg:
            return
        self.chat_input.delete(0, "end")
        self.chat_history.configure(state="normal")
        self.chat_history.insert("end", f"\nVous: {msg}\n")
        response = self._ask_ia(msg)
        self.chat_history.insert("end", f"IA: {response}\n")
        self.chat_history.see("end")
        self.chat_history.configure(state="disabled")

    def _quick_action(self, action: str) -> None:
        self.chat_input.delete(0, "end")
        self.chat_input.insert(0, action)
        self.send_message()

    def _ask_ia(self, msg: str) -> str:
        if services.is_connected("openrouter"):
            return self._ask_openrouter(msg)
        return self._local_fallback(msg)

    def _ask_openrouter(self, msg: str) -> str:
        try:
            client = services.get_client("openrouter")
            if not client:
                return self._local_fallback(msg)
            import urllib.request
            api_key = client.get("api_key")
            payload = '{"model":"mistralai/mistral-7b-instruct","messages":[{"role":"user","content":"' + msg.replace('"', '\\"') + '"}]}'.encode("utf-8")
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions",
                data=payload,
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                import json
                data = json.loads(resp.read().decode("utf-8"))
            return data.get("choices", [{}])[0].get("message", {}).get("content", "Réponse IA vide.")
        except Exception as exc:
            return f"Erreur OpenRouter: {exc}"

    def _local_fallback(self, msg: str) -> str:
        msg_lower = msg.lower()
        if any(word in msg_lower for word in ["topo", "topographie", "points"]):
            return "Mode Local: lecture topo simulée. Activez OpenRouter pour une vraie analyse."
        if any(word in msg_lower for word in ["tracé", "routier", "plan"]):
            return "Mode Local: génération de tracé simulée. Activez OpenRouter pour une vraie génération."
        if any(word in msg_lower for word in ["cubature", "volume", "métré"]):
            return "Mode Local: calcul de cubatures simulé. Activez OpenRouter pour un vrai calcul."
        if any(word in msg_lower for word in ["dqe", "estimatif", "devis"]):
            return "Mode Local: génération DQE simulée. Activez OpenRouter pour une vraie génération."
        if any(word in msg_lower for word in ["conformité", "pièces", "dossier"]):
            return "Mode Local: vérification de conformité simulée. Activez OpenRouter pour une vraie vérification."
        return f"Mode Local: mission '{msg}' reçue. Activez OpenRouter dans Configuration pour une vraie réponse IA."
