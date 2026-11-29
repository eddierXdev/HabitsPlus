"""Dashboard screen for the LifeOS experience."""

from __future__ import annotations

import flet as ft

from app.services.dashboard_service import DashboardService
from app.services.habit_service import HabitService
from app.widgets import layout, theme


class DashboardScreen:
    """Render a live, refreshing productivity dashboard."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self._column: ft.Column | None = None

    def _habits_block(self) -> ft.Control:
        habits = HabitService.list_habits()
        done_ids = HabitService.done_ids_today()
        if not habits:
            return layout.empty_state(
                "Sin hábitos registrados todavía.",
                icon=ft.icons.CHECKLIST_ROUNDED,
                bordered=False,
            )
        rows = [
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Icon(
                            name=(
                                ft.icons.CHECK_CIRCLE_ROUNDED
                                if h.id in done_ids
                                else ft.icons.CIRCLE_OUTLINED
                            ),
                            color=(
                                theme.GREEN
                                if h.id in done_ids
                                else theme.TEXT_FAINT
                            ),
                            size=20,
                        ),
                        ft.Text(
                            h.nombre,
                            color=theme.TEXT_STRONG,
                            expand=True,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.START,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.padding.symmetric(vertical=4),
            )
            for h in habits
        ]
        return ft.Column(controls=rows, spacing=8, tight=True)

    def _bullet_block(self, values: list[str], empty: str) -> ft.Control:
        if not values:
            return ft.Text(empty, color=theme.TEXT_FAINT, size=13)
        return ft.Column(
            controls=[
                ft.Text(f"• {value}", color=theme.TEXT_STRONG, size=13)
                for value in values
            ],
            spacing=6,
            tight=True,
        )

    def render(self) -> ft.Column:
        snapshot = DashboardService.build_snapshot()

        metrics = layout.metric_row(
            [
                layout.metric_card(
                    "Nivel", str(snapshot.level), theme.PURPLE,
                    icon=ft.icons.MILITARY_TECH_ROUNDED,
                ),
                layout.metric_card(
                    "XP", f"{snapshot.xp}", theme.TEAL,
                    icon=ft.icons.AUTO_AWESOME_ROUNDED,
                ),
                layout.metric_card(
                    "Racha", layout.days_label(snapshot.streak), theme.AMBER,
                    icon=ft.icons.LOCAL_FIRE_DEPARTMENT_ROUNDED,
                ),
                layout.metric_card(
                    "Meta", f"{snapshot.progress}%", theme.GREEN,
                    icon=ft.icons.FLAG_ROUNDED,
                ),
            ]
        )

        body = ft.ResponsiveRow(
            controls=[
                layout.section_card(
                    "Hábitos de hoy",
                    self._habits_block(),
                    col={"xs": 12, "md": 6},
                ),
                layout.section_card(
                    "Objetivos",
                    self._bullet_block(snapshot.goals, "Sin objetivos."),
                    ft.Divider(color=theme.BORDER),
                    ft.Text(
                        "Motivación",
                        size=theme.SECTION_TITLE_SIZE,
                        weight="bold",
                        color=theme.TEXT,
                    ),
                    ft.Text(snapshot.motivation, color=theme.ACCENT_SOFT, size=13),
                    col={"xs": 12, "md": 6},
                ),
            ],
            spacing=theme.GAP,
            run_spacing=theme.GAP,
        )

        progress_card = layout.section_card(
            "Progreso general",
            ft.ProgressBar(
                value=snapshot.progress / 100,
                color=theme.GREEN_BRIGHT,
                bgcolor=theme.TRACK,
            ),
            ft.Text(
                f"Avance actual: {snapshot.progress}%",
                color=theme.TEXT_SOFT,
                size=13,
            ),
            col={"xs": 12, "md": 6},
        )

        routines_card = layout.section_card(
            "Rutinas pendientes",
            self._bullet_block(
                snapshot.pending_routines,
                "Todo al día. Sin rutinas pendientes.",
            ),
            col={"xs": 12, "md": 6},
        )

        self._column = layout.screen(
            layout.page_header(
                "Dashboard",
                snapshot.summary(),
            ),
            metrics,
            body,
            ft.ResponsiveRow(
                controls=[progress_card, routines_card],
                spacing=theme.GAP,
                run_spacing=theme.GAP,
            ),
        )
        return self._column
