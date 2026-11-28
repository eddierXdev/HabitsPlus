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
from app.widgets import theme

# Width (px) below which the navigation rail collapses to icons only.
COMPACT_BREAKPOINT = 1024
WIDE_NAV_WIDTH = 216
COMPACT_NAV_WIDTH = 78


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
    page.title = "HabitsPlus"
    page.window.width = 1280
    page.window.height = 860
    page.window.min_width = 820
    page.window.min_height = 620
    page.padding = 0
    page.bgcolor = theme.BG
    page.theme_mode = ft.ThemeMode.DARK
    page.theme = ft.Theme(
        color_scheme=ft.ColorScheme(
            primary=theme.GREEN_BRIGHT,
            secondary=theme.ACCENT_SOFT,
            surface=theme.SURFACE,
            background=theme.BG,
        )
    )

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
        try:
            content_area.content = screens[index].render()
        except Exception as exc:  # noqa: BLE001
            content_area.content = ft.Container(
                content=ft.Text(
                    f"No se pudo cargar la pantalla: {exc}",
                    color=theme.RED,
                    selectable=True,
                ),
                padding=theme.GAP_LG,
            )
        content_area.update()

    def on_change(e: ft.ControlEvent) -> None:
        show_screen(int(e.control.selected_index))

    def brand(compact: bool) -> ft.Control:
        logo = ft.Container(
            content=ft.Icon(ft.icons.BOLT_ROUNDED, color=theme.BG, size=22),
            width=40,
            height=40,
            border_radius=theme.RADIUS_SM,
            bgcolor=theme.ACCENT_SOFT,
            alignment=ft.alignment.center,
        )
        if compact:
            return ft.Container(
                content=logo,
                padding=ft.padding.symmetric(vertical=18),
                alignment=ft.alignment.center,
            )
        return ft.Container(
            content=ft.Row(
                controls=[
                    logo,
                    ft.Column(
                        controls=[
                            ft.Text("LifeOS", size=18, weight="bold", color=theme.TEXT),
                            ft.Text("HabitsPlus v2", size=11, color=theme.TEXT_MUTED),
                        ],
                        spacing=0,
                        tight=True,
                    ),
                ],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.padding.only(left=16, right=16, top=18, bottom=10),
        )

    nav = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        min_width=WIDE_NAV_WIDTH,
        bgcolor=theme.NAV_BG,
        indicator_color=theme.SURFACE_ALT,
        leading=brand(compact=False),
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
        padding=ft.padding.symmetric(
            horizontal=theme.PAGE_PADDING_X, vertical=theme.PAGE_PADDING_Y
        ),
        expand=True,
    )

    def apply_nav_layout(compact: bool) -> None:
        nav.label_type = (
            ft.NavigationRailLabelType.NONE
            if compact
            else ft.NavigationRailLabelType.ALL
        )
        nav.min_width = COMPACT_NAV_WIDTH if compact else WIDE_NAV_WIDTH
        nav.leading = brand(compact)
        if nav.page is not None:
            nav.update()

    def on_resize(e: ft.ControlEvent) -> None:
        apply_nav_layout((page.width or page.window.width or 1280) < COMPACT_BREAKPOINT)

    apply_nav_layout((page.width or page.window.width or 1280) < COMPACT_BREAKPOINT)
    page.on_resize = on_resize

    shell = ft.Row(
        controls=[
            nav,
            ft.VerticalDivider(width=1, color=theme.BORDER),
            content_area,
        ],
        expand=True,
        spacing=0,
        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
    )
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