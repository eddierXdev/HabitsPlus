"""Statistics and analytics screen for LifeOS."""

from __future__ import annotations

import flet as ft

from app.services.habit_service import HabitService
from app.services.user_service import UserService

WEEK_LABELS = ["L", "M", "X", "J", "V", "S", "D"]


class StatisticsScreen:
    """Render weekly performance derived from completed habits."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page

    def _bar(self, label: str, value: int) -> ft.Column:
        bar_height = max(0, min(160, int(value * 1.6)))
        return ft.Column(
            [
                ft.Text(label, size=11, color="#CBD5E1"),
                ft.Container(
                    content=ft.Container(
                        width=28,
                        height=bar_height,
                        bgcolor="#22C55E",
                        border_radius=8,
                    ),
                    width=40,
                    height=160,
                    alignment=ft.alignment.bottom_center,
                    bgcolor="#111827",
                    border_radius=10,
                ),
                ft.Text(f"{value}%", size=11, color="#E2E8F0"),
            ],
            spacing=6,
            alignment=ft.MainAxisAlignment.END,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def _metric_card(self, title: str, value: str, accent: str) -> ft.Card:
        return ft.Card(
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Text(title, size=12, color="#A0AEC0"),
                        ft.Text(value, size=28, weight="bold", color=accent),
                    ],
                    tight=True,
                ),
                padding=20,
                border_radius=16,
                bgcolor="#111827",
            ),
            elevation=1,
        )

    def render(self) -> ft.Column:
        user = UserService.get_user()
        total = HabitService.total_completions()
        weekly = HabitService.completions_by_day(7)

        today = weekly[0][1]

        # completions_by_day() returns today first; render oldest -> newest.
        bars = [
            self._bar(WEEK_LABELS[day.weekday()], min(100, count * 8))
            for day, count in reversed(weekly)
        ]

        return ft.Column(
            controls=[
                ft.Text("Estadísticas", size=30, weight="bold", color="#F8FAFC"),
                ft.Text(
                    "Tus patrones de rendimiento y hábitos a lo largo de la semana.",
                    color="#A5F3FC",
                ),
                ft.Row(
                    controls=[
                        self._metric_card("Completados hoy", f"{today}", "#10B981"),
                        self._metric_card("Completados", f"{total}", "#14B8A6"),
                        self._metric_card("Racha", f"{user.racha} días", "#F59E0B"),
                    ],
                    wrap=True,
                    spacing=12,
                    run_spacing=12,
                ),
                ft.Card(
                    content=ft.Container(
                        content=ft.Column(
                            [
                                ft.Text("Rendimiento semanal (hábitos completados)", size=18, weight="bold", color="#F8FAFC"),
                                ft.Row(
                                    controls=bars,
                                    spacing=16,
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                ),
                            ],
                            spacing=14,
                        ),
                        padding=20,
                        border_radius=18,
                        bgcolor="#0F172A",
                    ),
                    elevation=1,
                ),
            ],
            spacing=18,
            expand=True,
        )