"""Smoke tests for the v2 responsive layout helpers and screens."""

from __future__ import annotations

import flet as ft

from app.main import _app_main
from app.screens.dashboard import DashboardScreen
from app.screens.goals import GoalsScreen
from app.screens.habits import HabitsScreen
from app.screens.profile import ProfileScreen
from app.screens.routines import RoutinesScreen
from app.screens.statistics import StatisticsScreen
from app.widgets import layout, theme

SCREENS = [
    DashboardScreen,
    HabitsScreen,
    RoutinesScreen,
    StatisticsScreen,
    GoalsScreen,
    ProfileScreen,
]


class _Window:
    width = 1280
    height = 860
    min_width = 820
    min_height = 620


class _StubPage:
    def __init__(self) -> None:
        self.window = _Window()
        self.width = 1280
        self.title = ""
        self.padding = 0
        self.bgcolor = None
        self.theme_mode = None
        self.theme = None
        self.on_resize = None
        self.added: list = []
        self.opened: list = []

    def add(self, *controls) -> None:
        self.added.extend(controls)

    def update(self) -> None:
        pass

    def open(self, control) -> None:
        self.opened.append(control)

    def close(self, control) -> None:
        pass


def _walk(control) -> list:
    """Recursively collect every control in a tree."""
    found = [control]
    content = getattr(control, "content", None)
    if isinstance(content, ft.Control):
        found.extend(_walk(content))
    for child in getattr(control, "controls", None) or []:
        if isinstance(child, ft.Control):
            found.extend(_walk(child))
    return found


def test_days_label_pluralization():
    assert layout.days_label(0) == "0 días"
    assert layout.days_label(1) == "1 día"
    assert layout.days_label(2) == "2 días"


def test_metric_row_breakpoints():
    row = layout.metric_row(
        [layout.metric_card(f"M{i}", str(i), theme.GREEN) for i in range(4)]
    )
    assert isinstance(row, ft.ResponsiveRow)
    assert len(row.controls) == 4
    for card in row.controls:
        assert card.col == {"xs": 12, "sm": 6, "md": 6, "lg": 3}

    row3 = layout.metric_row(
        [layout.metric_card(f"M{i}", str(i), theme.GREEN) for i in range(3)]
    )
    assert row3.controls[0].col == {"xs": 12, "sm": 6, "md": 4}


def test_metric_card_accepts_text_control():
    value = ft.Text("42", size=26, weight="bold")
    card = layout.metric_card("XP", value, theme.TEAL, icon=ft.icons.AUTO_AWESOME_ROUNDED)
    assert value in _walk(card)


def test_screen_root_is_scrollable():
    root = layout.screen(ft.Text("content"))
    assert isinstance(root, ft.Column)
    assert root.scroll == ft.ScrollMode.AUTO
    assert root.expand is True


def test_all_screens_render_scrollable_without_stretch_rows():
    page = _StubPage()
    for screen_cls in SCREENS:
        root = screen_cls(page).render()
        assert isinstance(root, ft.Column)
        assert root.scroll == ft.ScrollMode.AUTO
        for control in _walk(root):
            if isinstance(control, ft.ResponsiveRow):
                # STRETCH rows broke scrolling screens with expandable
                # metric values in Flet 0.24.1, leaving only the header.
                assert control.vertical_alignment != ft.CrossAxisAlignment.STRETCH


def test_app_shell_builds_and_navigates(monkeypatch):
    monkeypatch.setattr(ft.Container, "update", lambda self: None)
    monkeypatch.setattr(ft.NavigationRail, "update", lambda self: None)
    page = _StubPage()
    _app_main(page)
    assert len(page.added) == 1
    shell = page.added[0]
    assert isinstance(shell, ft.Row)
    assert shell.expand is True
    assert callable(page.on_resize)

    nav = shell.controls[0]
    assert isinstance(nav, ft.NavigationRail)
    assert len(nav.destinations) == len(SCREENS)

    # Selecting another destination must rebuild the content area.
    content_area = shell.controls[2]
    assert content_area.content is not None
    nav.selected_index = 1
    nav.on_change(
        ft.ControlEvent(target="1", name="change", data="1", control=nav, page=page)
    )
    assert content_area.content is not None
    assert content_area.content.scroll == ft.ScrollMode.AUTO
