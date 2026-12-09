"""Accès à un fournisseur IA réel, côté serveur uniquement.

Aucune réponse n'est simulée : sans clé configurée, la fonction lève
``AssistantUnavailable`` et l'API répond « Non disponible ».
"""
from __future__ import annotations

import json
import os
import urllib.request


class AssistantUnavailable(RuntimeError):
    """Aucun fournisseur IA n'est configuré."""


def answer_message(
    message: str,
    *,
    api_key: str | None = None,
    base_url: str | None = None,
    model: str | None = None,
    timeout: float = 15.0,
) -> str:
    if not message or not message.strip():
        raise ValueError("Message vide")

    key = api_key if api_key is not None else os.getenv("OPENROUTER_API_KEY", "")
    if not key.strip():
        raise AssistantUnavailable("Non disponible — aucun fournisseur IA configuré")

    base = (
        base_url
        or os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    ).rstrip("/")
    selected_model = model or os.getenv("MODEL_TEXT", "openai/gpt-4o")

    payload = json.dumps(
        {"model": selected_model, "messages": [{"role": "user", "content": message}]}
    ).encode("utf-8")
    request = urllib.request.Request(
        f"{base}/chat/completions",
        data=payload,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        data = json.loads(response.read().decode("utf-8"))

    content = data.get("choices", [{}])[0].get("message", {}).get("content")
    if not content:
        raise RuntimeError("Réponse IA vide")
    return content
