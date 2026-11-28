"""Reusable, responsive layout building blocks for the LifeOS UI."""

from __future__ import annotations

from collections.abc import Iterable

import flet as ft

from app.widgets import theme


def page_header(title: str, subtitle: str) -> ft.Column:
    """Return the standard screen heading block."""
    return ft.Column(
        controls=[
            ft.Text(title, size=theme.TITLE_SIZE, weight="bold", color=theme.TEXT),
            ft.Text(subtitle, size=14, color=theme.ACCENT_SOFT),
        ],
        spacing=theme.GAP_XS,
        tight=True,
    )


def _metric_columns(count: int) -> dict[str, int]:
    """Pick sensible breakpoints so metrics never squash on small windows."""
    if count <= 1:
        return {"xs": 12}
    if count == 2:
        return {"xs": 12, "sm": 6}
    if count == 3:
        return {"xs": 12, "sm": 6, "md": 4}
    return {"xs": 12, "sm": 6, "md": 6, "lg": 3}


def metric_card(
    title: str,
    value: str | ft.Text,
    accent: str,
    icon: str | None = None,
) -> ft.Container:
    """Build a single metric tile. Use :func:`metric_row` to place it."""
    value_text = value if isinstance(value, ft.Text) else ft.Text(
        str(value),
        size=theme.METRIC_VALUE_SIZE,
        weight="bold",
        color=accent,
    )
    texts = ft.Column(
        controls=[
            ft.Text(
                title,
                size=theme.METRIC_TITLE_SIZE,
                color=theme.TEXT_MUTED,
                weight="w500",
                max_lines=1,
                overflow=ft.TextOverflow.ELLIPSIS,
            ),
            value_text,
        ],
        spacing=2,
        tight=True,
        expand=True,
    )
    controls: list[ft.Control] = []
    if icon:
        controls.append(
            ft.Container(
                content=ft.Icon(icon, color=accent, size=22),
                width=40,
                height=40,
                border_radius=theme.RADIUS_SM,
                bgcolor=theme.SURFACE_ALT,
                alignment=ft.alignment.center,
            )
        )
    controls.append(texts)

    return ft.Container(
        content=ft.Row(
            controls=controls,
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=theme.GAP,
        bgcolor=theme.SURFACE_ALT,
        border=ft.border.all(1, theme.BORDER),
        border_radius=theme.RADIUS,
    )


def metric_row(
    cards: Iterable[ft.Container],
    columns: dict[str, int] | None = None,
) -> ft.ResponsiveRow:
    """Lay out metric cards on a responsive grid."""
    cards = list(cards)
    col = columns or _metric_columns(len(cards))
    # NOTE: do not use CrossAxisAlignment.STRETCH here. In Flet 0.24.1 it
    # collapses scrollable screens whose metric cards receive Text values,
    # leaving only the page header visible.
    row = ft.ResponsiveRow(
        spacing=theme.GAP,
        run_spacing=theme.GAP,
    )
    for card in cards:
        card.col = dict(col)
        row.controls.append(card)
    return row


def section_card(
    title: str,
    *controls: ft.Control,
    trailing: ft.Control | None = None,
    col: dict[str, int] | None = None,
    expand: bool = False,
) -> ft.Container:
    """Card with a section title and arbitrary body controls."""
    header: ft.Control
    title_text = ft.Text(
        title,
        size=theme.SECTION_TITLE_SIZE,
        weight="bold",
        color=theme.TEXT,
        expand=True,
    )
    if trailing is None:
        header = title_text
    else:
        header = ft.Row(
            controls=[title_text, trailing],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    card = ft.Container(
        content=ft.Column(
            controls=[header, *controls],
            spacing=12,
            tight=True,
        ),
        padding=theme.GAP_LG,
        bgcolor=theme.SURFACE,
        border=ft.border.all(1, theme.BORDER),
        border_radius=theme.RADIUS_LG,
        expand=expand,
    )
    if col is not None:
        card.col = dict(col)
    return card


def empty_state(
    text: str,
    icon: str = ft.icons.INBOX_ROUNDED,
    bordered: bool = True,
) -> ft.Container:
    """Friendly placeholder for empty lists."""
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Icon(icon, size=34, color=theme.TEXT_FAINT),
                ft.Text(text, color=theme.TEXT_MUTED, size=13),
            ],
            spacing=8,
            tight=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=28,
        alignment=ft.alignment.center,
        border=ft.border.all(1, theme.BORDER) if bordered else None,
        border_radius=theme.RADIUS,
        bgcolor=theme.SURFACE,
    )


def action_row(*controls: ft.Control) -> ft.Row:
    """Button row that wraps instead of overflowing on narrow windows."""
    return ft.Row(
        controls=list(controls),
        spacing=12,
        run_spacing=12,
        wrap=True,
    )


def primary_button(label: str, icon: str, on_click) -> ft.ElevatedButton:
    return ft.ElevatedButton(
        label,
        icon=icon,
        style=ft.ButtonStyle(color=theme.SURFACE, bgcolor=theme.ACCENT_SOFT),
        on_click=on_click,
    )


def secondary_button(label: str, icon: str, on_click) -> ft.OutlinedButton:
    return ft.OutlinedButton(label, icon=icon, on_click=on_click)


def status_pill(label: str, color: str) -> ft.Container:
    return ft.Container(
        content=ft.Text(label, color=color, size=11, weight="bold"),
        bgcolor=theme.TRACK,
        padding=ft.padding.symmetric(horizontal=10, vertical=6),
        border_radius=theme.RADIUS_SM,
    )


def days_label(days: int) -> str:
    """Human-friendly streak label with correct singular/plural."""
    return "1 día" if days == 1 else f"{days} días"


def screen(*controls: ft.Control) -> ft.Column:
    """Root scrollable screen container.

    Screens must not set ``expand=True`` on their children: this column owns
    the available space and scrolls when content grows.
    """
    return ft.Column(
        controls=list(controls),
        spacing=theme.SECTION_GAP,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
