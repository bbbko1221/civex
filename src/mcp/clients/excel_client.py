"""
Client MCP Excel - Pont vers excel-mcp-server (negokaz)
Communique via JSON-RPC en appelant le binaire npx / serveur Node.js
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class ExcelMCPClient:
    """Client vers excel-mcp-server via sous-processus Node"""

    def __init__(self, workbook_path: str | None = None):
        self.workbook_path = workbook_path
        self.process: subprocess.Popen | None = None

    def _ensure_process(self) -> subprocess.Popen:
        if self.process is None or self.process.poll() is not None:
            npx = "npx.cmd" if sys.platform == "win32" else "npx"
            self.process = subprocess.Popen(
                [npx, "--yes", "@negokaz/excel-mcp-server"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
            )
        return self.process

    def _call(self, tool: str, arguments: dict | None = None) -> dict:
        proc = self._ensure_process()
        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": tool, "arguments": arguments or {}}
        }
        if self.workbook_path and "fileAbsolutePath" not in (arguments or {}):
            payload["params"]["arguments"]["fileAbsolutePath"] = str(Path(self.workbook_path).resolve())
        try:
            proc.stdin.write(json.dumps(payload, ensure_ascii=False) + "\n")
            proc.stdin.flush()
            line = proc.stdout.readline()
            if not line:
                return {"success": False, "error": "No response from excel-mcp-server"}
            response = json.loads(line)
            if "error" in response:
                return {"success": False, "error": response["error"]}
            content = response.get("result", {}).get("content", [])
            text = next((c.get("text") for c in content if c.get("type") == "text"), "")
            try:
                return {"success": True, "result": json.loads(text) if text else {}}
            except Exception:
                return {"success": True, "result": {"raw": text}}
        except Exception as exc:
            logger.error("Erreur Excel MCP %s: %s", tool, exc)
            return {"success": False, "error": str(exc)}

    def describe_sheets(self, file_path: str | None = None) -> dict:
        return self._call("excel_describe_sheets", {"fileAbsolutePath": file_path or self.workbook_path})

    def read_sheet(self, sheet_name: str, range: str | None = None, show_formula: bool = False, show_style: bool = False, file_path: str | None = None) -> dict:
        params = {"sheetName": sheet_name, "showFormula": show_formula, "showStyle": show_style}
        if range:
            params["range"] = range
        return self._call("excel_read_sheet", {**params, "fileAbsolutePath": file_path or self.workbook_path})

    def write_to_sheet(self, sheet_name: str, values: Any, range: str, new_sheet: bool = False, file_path: str | None = None) -> dict:
        return self._call("excel_write_to_sheet", {
            "sheetName": sheet_name, "values": values, "range": range,
            "newSheet": new_sheet, "fileAbsolutePath": file_path or self.workbook_path
        })

    def create_table(self, sheet_name: str, range: str, table_name: str, file_path: str | None = None) -> dict:
        return self._call("excel_create_table", {
            "sheetName": sheet_name, "range": range, "tableName": table_name,
            "fileAbsolutePath": file_path or self.workbook_path
        })

    def copy_sheet(self, src_sheet_name: str, dst_sheet_name: str, file_path: str | None = None) -> dict:
        return self._call("excel_copy_sheet", {
            "srcSheetName": src_sheet_name, "dstSheetName": dst_sheet_name,
            "fileAbsolutePath": file_path or self.workbook_path
        })

    def format_range(self, sheet_name: str, range: str, styles: list[list[dict | None]], file_path: str | None = None) -> dict:
        return self._call("excel_format_range", {
            "sheetName": sheet_name, "range": range, "styles": styles,
            "fileAbsolutePath": file_path or self.workbook_path
        })

    def close(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            self.process.wait(timeout=5)
        self.process = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()


if __name__ == "__main__":
    with ExcelMCPClient() as client:
        print(client.describe_sheets())