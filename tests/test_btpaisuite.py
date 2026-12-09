"""
Tests unitaires - BTP AI Suite UI
"""
import pytest
import customtkinter as ctk
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from ui.btpaisuite.theme import (
    BACKGROUND, SURFACE, BORDER, TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
    ACCENT, GREEN, ORANGE, RED, PURPLE, CYAN,
    FONT_FAMILY, FONT_SIZE_XS, FONT_SIZE_SM, FONT_SIZE_BASE, FONT_SIZE_MD, FONT_SIZE_LG, FONT_SIZE_XL, FONT_SIZE_2XL,
    SPACING_XS, SPACING_SM, SPACING_MD, SPACING_LG, SPACING_XL, SPACING_2XL,
    RADIUS_SM, RADIUS_MD, RADIUS_LG, RADIUS_XL,
    SHADOW_SM, SHADOW_MD, SHADOW_LG,
    STATUS_ONLINE, STATUS_BUSY, STATUS_OFFLINE, STATUS_ERROR,
    SIDEBAR_WIDTH, RIGHT_PANEL_WIDTH, HEADER_HEIGHT, STATUSBAR_HEIGHT,
    Z_BASE, Z_HEADER, Z_SIDEBAR, Z_RIGHT_PANEL, Z_MODAL, Z_TOOLTIP,
)
from ui.btpaisuite.widgets.common import KPICard, StatusBadge, HeaderBar, StatusBar, SidebarNav, RightPanel
from ui.btpaisuite.main import BTPAISuiteApp
from ui.btpaisuite.splash import SplashScreen
from ui.btpaisuite.dashboard import DashboardPage
from ui.btpaisuite.workflow import WorkflowPage
from ui.btpaisuite.ai_assistant import AIAssistantPage
from ui.btpaisuite.mcp_manager import MCPManagerPage
from ui.btpaisuite.validation import ValidationPage
from ui.btpaisuite.metres import MetresPage
from ui.btpaisuite.admin import AdminPage
from ui.btpaisuite.settings_page import SettingsPage
from ui.btpaisuite.agent_orchestrator import AgentOrchestratorPage


def _is_tkinter_ok() -> bool:
    try:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        root = ctk.CTk()
        root.destroy()
        return True
    except Exception:
        return False


skip_gui = pytest.mark.skipif(not _is_tkinter_ok(), reason="tkinter indisponible dans l'environnement de test")


class TestTheme:
    def test_constants_defined(self):
        assert isinstance(BACKGROUND, str)
        assert isinstance(SURFACE, str)
        assert isinstance(ACCENT, str)
        assert isinstance(GREEN, str)
        assert isinstance(FONT_FAMILY, str)
        assert isinstance(SIDEBAR_WIDTH, int)
        assert isinstance(HEADER_HEIGHT, int)

    def test_spacing_positive(self):
        assert SPACING_XS > 0
        assert SPACING_SM > 0
        assert SPACING_MD > 0
        assert SPACING_LG > 0
        assert SPACING_XL > 0
        assert SPACING_2XL > 0

    def test_font_sizes_increasing(self):
        assert FONT_SIZE_XS < FONT_SIZE_SM < FONT_SIZE_BASE < FONT_SIZE_MD < FONT_SIZE_LG < FONT_SIZE_XL < FONT_SIZE_2XL

    def test_radius_positive(self):
        assert RADIUS_SM > 0
        assert RADIUS_MD > 0
        assert RADIUS_LG > 0

    def test_z_index_layers(self):
        assert Z_BASE < Z_HEADER < Z_SIDEBAR
        assert Z_RIGHT_PANEL > Z_BASE
        assert Z_TOOLTIP > Z_MODAL


@skip_gui
class TestWidgets:
    @pytest.fixture(autouse=True)
    def setup(self):
        try:
            ctk.set_appearance_mode("dark")
            ctk.set_default_color_theme("dark-blue")
            self.root = ctk.CTk()
            self.root.withdraw()
        except Exception as exc:
            pytest.skip(f"tkinter indisponible: {exc}", allow_module_level=False)

    def teardown_method(self):
        try:
            self.root.destroy()
        except Exception:
            pass

    def test_kpi_card_creation(self):
        card = KPICard(self.root, title="Test", value="100", subtitle="Sub", progress=0.5, color=GREEN, icon="📈")
        assert card is not None
        assert card.cget("fg_color") == SURFACE

    def test_status_badge_default(self):
        badge = StatusBadge(self.root, status="default", text="DEFAULT")
        assert badge is not None

    def test_status_badge_online(self):
        badge = StatusBadge(self.root, status="online", text="ONLINE")
        assert badge is not None

    def test_header_bar(self):
        header = HeaderBar(self.root, project_name="Test Project")
        assert header.cget("height") == HEADER_HEIGHT
        assert header.cget("fg_color") == SURFACE

    def test_status_bar(self):
        sb = StatusBar(self.root)
        assert sb.cget("height") == STATUSBAR_HEIGHT
        sb.set_message("Test message")


@skip_gui
class TestPages:
    @pytest.fixture(autouse=True)
    def setup(self):
        try:
            ctk.set_appearance_mode("dark")
            ctk.set_default_color_theme("dark-blue")
            self.root = ctk.CTk()
            self.root.withdraw()
        except Exception as exc:
            pytest.skip(f"tkinter indisponible: {exc}", allow_module_level=False)

    def teardown_method(self):
        try:
            self.root.destroy()
        except Exception:
            pass

    def test_dashboard_page_creation(self):
        page = DashboardPage(self.root)
        assert page is not None
        assert page.cget("fg_color") == BACKGROUND

    def test_workflow_page_creation(self):
        page = WorkflowPage(self.root)
        assert page is not None

    def test_ai_assistant_page_creation(self):
        page = AIAssistantPage(self.root)
        assert page is not None

    def test_mcp_manager_page_creation(self):
        page = MCPManagerPage(self.root)
        assert page is not None

    def test_validation_page_creation(self):
        page = ValidationPage(self.root)
        assert page is not None

    def test_metres_page_creation(self):
        page = MetresPage(self.root)
        assert page is not None

    def test_admin_page_creation(self):
        page = AdminPage(self.root)
        assert page is not None

    def test_settings_page_creation(self):
        page = SettingsPage(self.root)
        assert page is not None

    def test_orchestrator_page_creation(self):
        page = AgentOrchestratorPage(self.root)
        assert page is not None


class TestSplashScreen:
    def test_splash_import(self):
        assert SplashScreen is not None

    @skip_gui
    def test_splash_creation(self):
        splash = SplashScreen()
        assert splash.root is not None
        # Do not run checks thread in test to avoid mainloop conflict
        splash.close()