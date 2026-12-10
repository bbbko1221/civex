"""Découpage par article et recherche hybride (mots-clés pondérés).

Sans pgvector disponible, la recherche repose sur un score TF-IDF de mots-clés.
Les embeddings peuvent être ajoutés plus tard sans changer l'API.
"""
from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass

ARTICLE_RE = re.compile(r"(?im)^\s*(article\s+\d+[^\n:]*)\s*$")
TOKEN_RE = re.compile(r"[a-z0-9]+")

STOPWORDS = {
    "les", "des", "une", "est", "que", "qui", "pour", "dans", "sur", "avec",
    "aux", "par", "pas", "plus", "son", "ses", "leur", "leurs", "cette", "ces",
    "the", "and", "for", "with", "from", "that", "this", "are", "was",
}


def normalize(text: str) -> str:
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()


def tokenize(text: str) -> list[str]:
    return [
        token
        for token in TOKEN_RE.findall(normalize(text))
        if len(token) >= 3 and token not in STOPWORDS
    ]


def chunk_document(text: str, page: int | None = None, max_chars: int = 1200):
    """Découpe par articles si présents, sinon par blocs de taille fixe."""
    matches = list(ARTICLE_RE.finditer(text))
    if matches:
        for index, match in enumerate(matches):
            start = match.end()
            end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
            content = text[start:end].strip()
            if content:
                yield match.group(1).strip(), page, content
        return

    stripped = text.strip()
    if not stripped:
        return
    for offset in range(0, len(stripped), max_chars):
        content = stripped[offset:offset + max_chars].strip()
        if content:
            yield None, page, content


@dataclass
class Retrieved:
    source_id: int
    title: str
    article: str | None
    page: int | None
    content: str
    score: float


def rank(query: str, candidates: list[dict], top_k: int = 5) -> list[Retrieved]:
    query_tokens = tokenize(query)
    if not query_tokens or not candidates:
        return []

    prepared = [(candidate, tokenize(candidate["content"])) for candidate in candidates]
    total = len(prepared)
    document_frequency: dict[str, int] = {}
    for _, tokens in prepared:
        for token in set(tokens):
            document_frequency[token] = document_frequency.get(token, 0) + 1

    def idf(token: str) -> float:
        return math.log((total + 1) / (document_frequency.get(token, 1) + 1)) + 1

    normalized_query = normalize(query)
    results: list[Retrieved] = []
    for candidate, tokens in prepared:
        token_set = set(tokens)
        overlap = [token for token in query_tokens if token in token_set]
        if not overlap:
            continue
        score = sum(idf(token) for token in overlap) / math.sqrt(len(tokens) + 1)
        if normalize(candidate["content"]).find(normalized_query) != -1:
            score += 1.5
        results.append(
            Retrieved(
                source_id=candidate["source_id"],
                title=candidate["title"],
                article=candidate.get("article"),
                page=candidate.get("page"),
                content=candidate["content"],
                score=round(score, 4),
            )
        )

    results.sort(key=lambda item: item.score, reverse=True)
    return results[:top_k]
