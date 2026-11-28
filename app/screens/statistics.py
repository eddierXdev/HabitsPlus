"""Statistics and analytics screen for LifeOS."""

from __future__ import annotations

import flet as ft

from app.services.habit_service import HabitService
from app.services.user_service import UserService
from app.widgets import layout, theme

WEEK_LABELS = ["L", "M", "X", "J", "V", "S", "D"]
CHART_HEIGHT = 150


class StatisticsScreen:
    """Render weekly performance derived from completed habits."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page

    def _bar(self, label: str, value: int) -> ft.Column:
        value = max(0, min(100, value))
        filled = max(2, round((CHART_HEIGHT - 8) * value / 100))
        track = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Container(expand=True),
                    ft.Container(
                        height=filled,
                        bgcolor=theme.GREEN_BRIGHT,
                        border_radius=6,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                spacing=0,
            ),
            height=CHART_HEIGHT,
            padding=4,
            bgcolor=theme.SURFACE_ALT,
            border=ft.border.all(1, theme.BORDER),
            border_radius=theme.RADIUS_SM,
        )
        return ft.Column(
            controls=[
                ft.Text(
                    label,
                    size=11,
                    color=theme.TEXT_SOFT,
                    text_align=ft.TextAlign.CENTER,
                ),
                track,
                ft.Text(
                    f"{value}%",
                    size=11,
                    color=theme.TEXT_STRONG,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            spacing=6,
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )

    def render(self) -> ft.Column:
        user = UserService.get_user()
        total = HabitService.total_completions()
        weekly = HabitService.completions_by_day(7)

        today = weekly[0][1]
        week_total = sum(count for _, count in weekly)
        best_day, best_count = max(weekly, key=lambda item: item[1])

        # completions_by_day() returns today first; render oldest -> newest.
        bars = [
            self._bar(WEEK_LABELS[day.weekday()], min(100, count * 8))
            for day, count in reversed(weekly)
        ]

        metrics = layout.metric_row(
            [
                layout.metric_card(
                    "Completados hoy", f"{today}", theme.GREEN,
                    icon=ft.icons.TODAY_ROUNDED,
                ),
                layout.metric_card(
                    "Completados", f"{total}", theme.TEAL,
                    icon=ft.icons.DONE_ALL_ROUNDED,
                ),
                layout.metric_card(
                    "Racha", layout.days_label(user.racha), theme.AMBER,
                    icon=ft.icons.LOCAL_FIRE_DEPARTMENT_ROUNDED,
                ),
            ]
        )

        chart = layout.section_card(
            "Rendimiento semanal",
            ft.Text(
                "Hábitos completados por día (escala 0–100%).",
                size=12,
                color=theme.TEXT_MUTED,
            ),
            ft.Row(controls=bars, spacing=10),
        )

        summary = layout.section_card(
            "Resumen",
            ft.Row(
                controls=[
                    ft.Text("Esta semana", color=theme.TEXT_SOFT, expand=True),
                    ft.Text(
                        f"{week_total} hábitos",
                        color=theme.ACCENT_SOFT,
                        weight="bold",
                    ),
                ]
            ),
            ft.Row(
                controls=[
                    ft.Text("Mejor día", color=theme.TEXT_SOFT, expand=True),
                    ft.Text(
                        f"{WEEK_LABELS[best_day.weekday()]} · {best_count}",
                        color=theme.GREEN_BRIGHT,
                        weight="bold",
                    ),
                ]
            ),
            ft.Divider(color=theme.BORDER),
            ft.Text(
                "La constancia importa más que la intensidad: vuelve cada día.",
                size=12,
                color=theme.TEXT_MUTED,
            ),
        )

        return layout.screen(
            layout.page_header(
                "Estadísticas",
                "Tus patrones de rendimiento y hábitos a lo largo de la semana.",
            ),
            metrics,
            chart,
            summary,
        )
