"""Profile and personal growth screen for LifeOS."""

from __future__ import annotations

import flet as ft

from app.services.user_service import UserService


class ProfileScreen:
    """Render the player profile backed by the in-app user record."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page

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
        # Read the profile on every render so XP, level and streak stay fresh
        # after completing habits from other screens.
        user = UserService.get_user()
        return ft.Column(
            controls=[
                ft.Text("Perfil", size=30, weight="bold", color="#F8FAFC"),
                ft.Text("Tu identidad, tus hábitos y tu evolución personal.", color="#A5F3FC"),
                ft.Card(
                    content=ft.Container(
                        content=ft.Row(
                            [
                                ft.CircleAvatar(
                                    content=ft.Icon(ft.icons.PERSON, color="#0F172A"),
                                    bgcolor="#A5F3FC",
                                    radius=42,
                                ),
                                ft.Column(
                                    [
                                        ft.Text(user.nombre, size=24, weight="bold", color="#F8FAFC"),
                                        ft.Text("Productor de foco y energía", color="#CBD5E1"),
                                        ft.Text(f"Nivel {user.nivel} • {user.experiencia} XP", color="#A5F3FC"),
                                    ],
                                    spacing=4,
                                    tight=True,
                                ),
                            ],
                            spacing=20,
                            alignment=ft.MainAxisAlignment.START,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        padding=22,
                        border_radius=18,
                        bgcolor="#0F172A",
                    ),
                    elevation=1,
                ),
                ft.Row(
                    controls=[
                        self._metric_card("Racha", f"{user.racha} días", "#F59E0B"),
                        self._metric_card("Monedas", f"{user.monedas}", "#FACC15"),
                        self._metric_card("Nivel", f"{user.nivel}", "#22C55E"),
                        self._metric_card("XP", f"{user.experiencia}", "#14B8A6"),
                    ],
                    wrap=True,
                    spacing=12,
                    run_spacing=12,
                ),
                ft.Card(
                    content=ft.Container(
                        content=ft.Column(
                            [
                                ft.Text("Logros", size=18, weight="bold", color="#F8FAFC"),
                                ft.Text("• Primer racha de 7 días", color="#E2E8F0"),
                                ft.Text("• 30 hábitos completados", color="#E2E8F0"),
                                ft.Text("• Meta semanal superada", color="#E2E8F0"),
                                ft.Text("• Constancia acumulada 89%", color="#E2E8F0"),
                            ],
                            spacing=8,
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