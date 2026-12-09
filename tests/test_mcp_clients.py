"""
Tests unitaires - MCP clients et orchestrateur
"""
from pathlib import Path
import sys
import json
import shutil
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.mcp.clients.autocad_client import AutoCADMCPClient
from src.mcp.clients.revit_client import RevitMCPClient
from src.mcp.clients.excel_client import ExcelMCPClient
from src.mcp.clients.covadis_client import CovadisMCPClient
from src.orchestrator.real_mcp_orchestrator import RealMCPOrchestrator


class TestAutoCADMCPClient:
    def test_client_instantiation(self):
        client = AutoCADMCPClient()
        assert client is not None
        assert client.tcp is not None
        assert client.http is not None

    def test_list_commands_fallback(self):
        client = AutoCADMCPClient()
        result = client.list_commands()
        assert isinstance(result, dict)

    def test_connect_returns_dict_or_none(self):
        client = AutoCADMCPClient()
        result = client.connect()
        assert result is None or isinstance(result, dict)


class TestRevitMCPClient:
    def test_client_instantiation(self):
        client = RevitMCPClient()
        assert client is not None
        assert client.endpoint is not None

    def test_health_returns_dict(self):
        client = RevitMCPClient()
        result = client.health()
        assert isinstance(result, dict)

    def test_get_levels_returns_dict(self):
        client = RevitMCPClient()
        result = client.get_levels()
        assert isinstance(result, dict)


class TestExcelMCPClient:
    def test_client_instantiation(self):
        client = ExcelMCPClient()
        assert client is not None

    def test_describe_sheets_signature(self):
        client = ExcelMCPClient()
        assert callable(getattr(client, "describe_sheets"))

    def test_read_sheet_signature(self):
        client = ExcelMCPClient()
        assert callable(getattr(client, "read_sheet"))

    def test_write_to_sheet_signature(self):
        client = ExcelMCPClient()
        assert callable(getattr(client, "write_to_sheet"))

    def test_close_signature(self):
        client = ExcelMCPClient()
        assert callable(getattr(client, "close"))


class TestCovadisMCPClient:
    def test_client_instantiation(self):
        client = CovadisMCPClient()
        assert client is not None

    def test_connect_returns_dict(self):
        client = CovadisMCPClient()
        result = client.connect()
        assert isinstance(result, dict)


class TestRealMCPOrchestrator:
    def test_orchestrator_instantiation(self):
        orch = RealMCPOrchestrator()
        assert orch is not None
        assert orch.autocad is not None
        assert orch.revit is not None
        assert orch.excel is not None
        assert orch.covadis is not None

    def test_connect_all_returns_dict(self):
        orch = RealMCPOrchestrator()
        result = orch.connect_all()
        assert isinstance(result, dict)
        assert "autocad" in result
        assert "revit" in result
        assert "covadis" in result

    def test_available_before_connect(self):
        orch = RealMCPOrchestrator()
        assert isinstance(orch.available("autocad"), bool)