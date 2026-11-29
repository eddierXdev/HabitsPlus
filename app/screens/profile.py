"""Profile and personal growth screen for LifeOS."""

from __future__ import annotations

import flet as ft

from app.services.user_service import UserService
from app.widgets import layout, theme

ACHIEVEMENTS = [
    ("Primer racha de 7 días", ft.icons.LOCAL_FIRE_DEPARTMENT_ROUNDED, theme.AMBER),
    ("30 hábitos completados", ft.icons.DONE_ALL_ROUNDED, theme.GREEN),
    ("Meta semanal superada", ft.icons.FLAG_ROUNDED, theme.TEAL),
    ("Constancia acumulada 89%", ft.icons.INSIGHTS_ROUNDED, theme.PURPLE),
]


class ProfileScreen:
    """Render the player profile backed by the in-app user record."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page

    def render(self) -> ft.Column:
        # Read the profile on every render so XP, level and streak stay fresh
        # after completing habits from other screens.
        user = UserService.get_user()
        xp_into_level = user.experiencia % 100

        profile_card = layout.section_card(
            "Tu identidad",
            ft.Row(
                controls=[
                    ft.CircleAvatar(
                        content=ft.Icon(ft.icons.PERSON, color=theme.BG),
                        bgcolor=theme.ACCENT_SOFT,
                        radius=42,
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                user.nombre,
                                size=24,
                                weight="bold",
                                color=theme.TEXT,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Text(
                                "Productor de foco y energía",
                                color=theme.TEXT_SOFT,
                                size=13,
                            ),
                            ft.Text(
                                f"Nivel {user.nivel} • {user.experiencia} XP",
                                color=theme.ACCENT_SOFT,
                                size=13,
                            ),
                        ],
                        spacing=4,
                        tight=True,
                        expand=True,
                    ),
                ],
                spacing=20,
                alignment=ft.MainAxisAlignment.START,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            ft.ProgressBar(
                value=xp_into_level / 100,
                color=theme.GREEN_BRIGHT,
                bgcolor=theme.TRACK,
            ),
            ft.Text(
                f"{xp_into_level} / 100 XP para el siguiente nivel",
                size=12,
                color=theme.TEXT_MUTED,
            ),
        )

        metrics = layout.metric_row(
            [
                layout.metric_card(
                    "Racha", layout.days_label(user.racha), theme.AMBER,
                    icon=ft.icons.LOCAL_FIRE_DEPARTMENT_ROUNDED,
                ),
                layout.metric_card(
                    "Monedas", f"{user.monedas}", theme.YELLOW,
                    icon=ft.icons.MONETIZATION_ON_ROUNDED,
                ),
                layout.metric_card(
                    "Nivel", f"{user.nivel}", theme.GREEN_BRIGHT,
                    icon=ft.icons.MILITARY_TECH_ROUNDED,
                ),
                layout.metric_card(
                    "XP", f"{user.experiencia}", theme.TEAL,
                    icon=ft.icons.AUTO_AWESOME_ROUNDED,
                ),
            ]
        )

        achievements = layout.section_card(
            "Logros",
            *[
                ft.Row(
                    controls=[
                        ft.Icon(icon, color=color, size=20),
                        ft.Text(
                            label,
                            color=theme.TEXT_STRONG,
                            size=13,
                            expand=True,
                        ),
                        ft.Icon(
                            ft.icons.CHECK_CIRCLE_ROUNDED,
                            color=theme.GREEN,
                            size=18,
                        ),
                    ],
                    spacing=12,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                )
                for label, icon, color in ACHIEVEMENTS
            ],
        )

        return layout.screen(
            layout.page_header(
                "Perfil",
                "Tu identidad, tus hábitos y tu evolución personal.",
            ),
            profile_card,
            metrics,
            achievements,
        )
