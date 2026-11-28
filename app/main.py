"""Application entry point for LifeOS."""

from __future__ import annotations

import os
import sys

import flet as ft

from app.ai.base import AIService
from app.ai.providers import GeminiFreeProvider
from app.config import settings
from app.database.database import init_db
from app.screens.dashboard import DashboardScreen
from app.screens.goals import GoalsScreen
from app.screens.habits import HabitsScreen
from app.screens.profile import ProfileScreen
from app.screens.routines import RoutinesScreen
from app.screens.statistics import StatisticsScreen
from app.services.dashboard_service import DashboardService


def _console_boot() -> None:
    """Run the console bootstrap for the app when launched in terminal mode."""
    init_db()
    snapshot = DashboardService.build_snapshot()
    ai_service = AIService(GeminiFreeProvider())
    print(f"LifeOS starting with app name: {settings.app_name}")
    print(f"Nivel: {snapshot.level} | XP: {snapshot.xp} | Racha: {snapshot.streak}")
    print(ai_service.get_motivation(snapshot.motivation))


def _app_main(page: ft.Page) -> None:
    """Build a premium desktop-style LifeOS shell."""
    page.title = "LifeOS"
    page.window.width = 1280
    page.window.height = 860
    page.padding = 0
    page.bgcolor = "#020817"

    navigation_items = [
        ("Dashboard", ft.icons.DASHBOARD_ROUNDED),
        ("Hábitos", ft.icons.CHECKLIST_ROUNDED),
        ("Rutinas", ft.icons.SCHEDULE_ROUNDED),
        ("Estadísticas", ft.icons.QUERY_STATS_ROUNDED),
        ("Objetivos", ft.icons.TRACK_CHANGES_ROUNDED),
        ("Perfil", ft.icons.PERSON_ROUNDED),
    ]

    screens = [
        DashboardScreen(page),
        HabitsScreen(page),
        RoutinesScreen(page),
        StatisticsScreen(page),
        GoalsScreen(page),
        ProfileScreen(page),
    ]

    def show_screen(index: int) -> None:
        nav.selected_index = index
        content_area.content = screens[index].render()
        content_area.update()

    def on_change(e: ft.ControlEvent) -> None:
        show_screen(int(e.control.selected_index))

    nav = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        min_width=220,
        bgcolor="#0B1120",
        # NOTE: `extended=True` cannot be combined with label_type=ALL in
        # Flutter's NavigationRail; labels are already shown by label_type.
        destinations=[
            ft.NavigationRailDestination(icon=icon, label=label)
            for label, icon in navigation_items
        ],
        on_change=on_change,
    )

    content_area = ft.Container(
        content=screens[0].render(),
        padding=20,
        expand=True,
    )

    shell = ft.Row([nav, content_area], expand=True)
    page.add(shell)
    page.update()


def _run_with_error_trap(builder):
    """Run the UI builder but surface exceptions inside the window."""
    import traceback

    def wrapped(page: ft.Page) -> None:
        try:
            builder(page)
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            try:
                page.clean()
                page.add(
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.Icon(ft.icons.ERROR_OUTLINE_ROUNDED, color="#F87171"),
                                ft.Text("Ocurrió un error interno. Avisa a Eddier con esta copia:", weight="bold", color="#F87171"),
                            ],
                            spacing=10,
                        ),
                        padding=16,
                    )
                )
                page.add(ft.Text(traceback.format_exc(), selectable=True, color="#E2E8F0", size=12))
                page.theme_mode = ft.ThemeMode.DARK
                page.padding = 24
                page.update()
            except Exception:  # noqa: BLE001
                pass

    return wrapped


def main() -> None:
    """Start the LifeOS app."""
    _console_boot()
    frozen = getattr(sys, "frozen", False)
    view = os.environ.get("LIFEOS_VIEW", "desktop" if frozen else "browser").lower()
    app_view = (
        ft.AppView.FLET_APP if view == "desktop" else ft.AppView.WEB_BROWSER
    )
    ft.app(target=_run_with_error_trap(_app_main), view=app_view)


if __name__ == "__main__":
    main()