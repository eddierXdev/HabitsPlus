"""Dashboard screen for the LifeOS experience."""

from __future__ import annotations

import flet as ft

from app.services.dashboard_service import DashboardService
from app.services.habit_service import HabitService


class DashboardScreen:
    """Render a live, refreshing productivity dashboard."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self._column: ft.Column | None = None

    def _metric_card(self, title: str, value: str, accent: str) -> ft.Card:
        return ft.Card(
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Text(title, size=12, color="#A0AEC0", weight="w500"),
                        ft.Text(value, size=28, weight="bold", color=accent),
                    ],
                    tight=True,
                    spacing=4,
                ),
                padding=20,
                border_radius=16,
                bgcolor="#111827",
            ),
            elevation=1,
        )

    def _section_title(self, label: str) -> ft.Text:
        return ft.Text(label, size=18, weight="bold", color="#E5E7EB")

    def _habits_column(self) -> ft.Column:
        habits = HabitService.list_habits()
        done_ids = HabitService.done_ids_today()
        rows = [
            ft.Container(
                content=ft.Row(
                    [
                        ft.Icon(
                            name=ft.icons.CHECK_CIRCLE_ROUNDED
                            if h.id in done_ids
                            else ft.icons.CIRCLE_OUTLINED,
                            color="#10B981" if h.id in done_ids else "#475569",
                        ),
                        ft.Text(h.nombre, color="#E5E7EB"),
                    ],
                    alignment=ft.MainAxisAlignment.START,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=ft.padding.only(top=4, bottom=4),
            )
            for h in habits
        ]
        if not rows:
            rows = [ft.Text("Sin hábitos registrados", color="#64748B")]
        return ft.Column(rows, spacing=8)

    def _goals_block(self, goals: list[str]) -> list[ft.Control]:
        if goals:
            return [ft.Text(f"• {goal}", color="#E5E7EB") for goal in goals]
        return [ft.Text("Sin objetivos.", color="#64748B")]

    def _pending_block(self, routines: list[str]) -> list[ft.Control]:
        if routines:
            return [ft.Text(f"• {routine}", color="#E5E7EB") for routine in routines]
        return [ft.Text("Todo al día. Sin rutinas pendientes.", color="#64748B")]

    def render(self) -> ft.Column:
        snapshot = DashboardService.build_snapshot()

        self._column = ft.Column(
            controls=[
                ft.Text("LifeOS", size=30, weight="bold", color="#F9FAFB"),
                ft.Text(
                    snapshot.summary(),
                    size=16,
                    color="#A5F3FC",
                ),
                ft.Row(
                    controls=[
                        self._metric_card("Nivel", str(snapshot.level), "#7C3AED"),
                        self._metric_card("XP", f"{snapshot.xp}", "#14B8A6"),
                        self._metric_card("Racha", f"{snapshot.streak} días", "#F59E0B"),
                        self._metric_card("Meta", f"{snapshot.progress}%", "#10B981"),
                    ],
                    wrap=True,
                    spacing=12,
                    run_spacing=12,
                ),
                ft.Row(
                    controls=[
                        ft.Card(
                            content=ft.Container(
                                content=ft.Column(
                                    [
                                        self._section_title("Hábitos de hoy"),
                                        self._habits_column(),
                                    ],
                                    spacing=12,
                                ),
                                padding=20,
                                border_radius=18,
                                bgcolor="#0F172A",
                            ),
                            elevation=1,
                        ),
                        ft.Card(
                            content=ft.Container(
                                content=ft.Column(
                                    [
                                        self._section_title("Objetivos"),
                                        *self._goals_block(snapshot.goals),
                                        ft.Divider(color="#334155"),
                                        self._section_title("Motivación"),
                                        ft.Text(snapshot.motivation, color="#CFFAFE", size=14),
                                    ],
                                    spacing=10,
                                ),
                                padding=20,
                                border_radius=18,
                                bgcolor="#0F172A",
                            ),
                            elevation=1,
                        ),
                    ],
                    expand=True,
                    spacing=16,
                ),
                ft.Card(
                    content=ft.Container(
                        content=ft.Column(
                            [
                                self._section_title("Progreso general"),
                                ft.ProgressBar(value=snapshot.progress / 100, color="#22C55E", bgcolor="#1F2937"),
                                ft.Text(f"Avance actual: {snapshot.progress}%", color="#D1FAE5"),
                                self._section_title("Rutinas pendientes"),
                                *self._pending_block(snapshot.pending_routines),
                            ],
                            spacing=12,
                        ),
                        padding=20,
                        border_radius=18,
                        bgcolor="#0F172A",
                    ),
                    elevation=1,
                ),
            ],
            spacing=20,
            expand=True,
        )
        return self._column