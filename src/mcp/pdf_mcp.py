"""
Client MCP PDF - Extraction et analyse de documents PDF
Utilise pdfplumber pour l'extraction texte/tableaux
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class PDFExtractionResult:
    text: str
    tables: list[list[list[str]]]
    metadata: dict[str, Any]


class PDFMCPClient:
    """Client MCP pour opérations PDF"""

    def __init__(self):
        self._pdfplumber = None
        self._ensure_deps()

    def _ensure_deps(self):
        try:
            import pdfplumber  # noqa: F401
            self._pdfplumber = True
        except ImportError:
            logger.warning("pdfplumber non installé: pip install pdfplumber")

    def extract_text(self, file_path: str | Path, max_pages: int | None = None) -> dict[str, Any]:
        if not self._pdfplumber:
            return {"success": False, "error": "pdfplumber non disponible"}

        path = Path(file_path)
        if not path.exists():
            return {"success": False, "error": f"Fichier introuvable: {file_path}"}

        try:
            import pdfplumber
            texts: list[str] = []
            tables: list[list[list[str]]] = []
            metadata: dict[str, Any] = {}

            with pdfplumber.open(str(path)) as pdf:
                metadata["pages"] = len(pdf.pages)
                metadata["author"] = pdf.metadata.get("Author") if pdf.metadata else None
                metadata["title"] = pdf.metadata.get("Title") if pdf.metadata else None

                for idx, page in enumerate(pdf.pages):
                    if max_pages is not None and idx >= max_pages:
                        break
                    page_text = page.extract_text() or ""
                    if page_text.strip():
                        texts.append(page_text)

                    page_tables = page.extract_tables()
                    if page_tables:
                        tables.extend(page_tables)

            result = PDFExtractionResult(
                text="\n\n".join(texts),
                tables=tables,
                metadata=metadata,
            )
            return {
                "success": True,
                "text": result.text,
                "tables_count": len(result.tables),
                "tables": result.tables[:10],
                "metadata": result.metadata,
            }
        except Exception as exc:
            logger.error("Erreur extraction PDF %s: %s", file_path, exc)
            return {"success": False, "error": str(exc)}

    def extract_tables(self, file_path: str | Path, max_pages: int | None = None) -> dict[str, Any]:
        if not self._pdfplumber:
            return {"success": False, "error": "pdfplumber non disponible"}

        path = Path(file_path)
        if not path.exists():
            return {"success": False, "error": f"Fichier introuvable: {file_path}"}

        try:
            import pdfplumber
            tables: list[list[list[str]]] = []
            with pdfplumber.open(str(path)) as pdf:
                for idx, page in enumerate(pdf.pages):
                    if max_pages is not None and idx >= max_pages:
                        break
                    page_tables = page.extract_tables()
                    if page_tables:
                        tables.extend(page_tables)
            return {"success": True, "tables": tables[:20], "count": len(tables)}
        except Exception as exc:
            logger.error("Erreur tableaux PDF %s: %s", file_path, exc)
            return {"success": False, "error": str(exc)}

    def health(self) -> dict[str, Any]:
        return {
            "success": True,
            "pdfplumber_available": bool(self._pdfplumber),
        }
