"""Goals and milestones screen for LifeOS."""

from __future__ import annotations

import flet as ft

from app.models.goal import Goal
from app.services.goal_service import GoalService
from app.utils.errors import guard
from app.widgets import layout, theme


class GoalsScreen:
    """Create, update, and complete goals with progress tracking."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self._list: ft.Column | None = None
        self._active_count: ft.Text | None = None
        self._next_goal: ft.Text | None = None

    def _goals(self) -> list[Goal]:
        return GoalService.list_goals()

    @guard
    def _refresh(self) -> None:
        goals = self._goals()
        if goals:
            self._list.controls = [self._goal_card(g) for g in goals]
        else:
            self._list.controls = [
                layout.empty_state(
                    "Sin objetivos activos. Añade una meta para dar dirección a tus hábitos.",
                    icon=ft.icons.TRACK_CHANGES_ROUNDED,
                )
            ]
        active = len(goals)
        self._active_count.value = str(active)
        next_goal = min(goals, key=lambda g: g.progreso) if goals else None
        self._next_goal.value = next_goal.nombre if next_goal else "Sin objetivos"
        if self._list.page is not None:
            self._list.update()
            self._active_count.update()
            self._next_goal.update()

    def _goal_card(self, goal: Goal) -> ft.Container:
        details = f"Plazo: {goal.plazo or 'Sin fecha'}"
        if goal.descripcion:
            details += f" · {goal.descripcion}"

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(
                                goal.nombre,
                                size=16,
                                weight="bold",
                                color=theme.TEXT,
                                expand=True,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Text(
                                goal.recompensa or "+0 XP",
                                size=12,
                                color=theme.ACCENT_SOFT,
                                weight="bold",
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Text(
                        details,
                        color=theme.TEXT_SOFT,
                        size=12,
                        max_lines=2,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                    ft.ProgressBar(
                        value=goal.progreso / 100,
                        color=theme.GREEN_BRIGHT,
                        bgcolor=theme.TRACK,
                    ),
                    ft.Row(
                        controls=[
                            ft.Text(
                                f"Progreso: {goal.progreso}%",
                                color=theme.TEXT_SOFT,
                                size=12,
                                expand=True,
                            ),
                            ft.IconButton(
                                icon=ft.icons.REMOVE_CIRCLE_OUTLINE_ROUNDED,
                                icon_color=theme.TEXT_MUTED,
                                tooltip="Restar 10%",
                                on_click=lambda e, gid=goal.id: self._adjust(gid, -10),
                            ),
                            ft.IconButton(
                                icon=ft.icons.ADD_CIRCLE_OUTLINE_ROUNDED,
                                icon_color=theme.GREEN_BRIGHT,
                                tooltip="Sumar 10%",
                                on_click=lambda e, gid=goal.id: self._adjust(gid, 10),
                            ),
                            ft.IconButton(
                                icon=ft.icons.DELETE_OUTLINE_ROUNDED,
                                icon_color=theme.TEXT_FAINT,
                                tooltip="Eliminar objetivo",
                                on_click=lambda e, gid=goal.id: self._delete(gid),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                ],
                spacing=10,
                tight=True,
            ),
            padding=theme.GAP,
            bgcolor=theme.SURFACE,
            border=ft.border.all(1, theme.BORDER),
            border_radius=theme.RADIUS,
        )

    @guard
    def _adjust(self, goal_id: int, delta: int) -> None:
        progress = GoalService.update_progress(goal_id, delta)
        self.page.open(
            ft.SnackBar(ft.Text(f"Objetivo al {progress}%"))
        )
        self._refresh()

    @guard
    def _delete(self, goal_id: int) -> None:
        GoalService.delete_goal(goal_id)
        self.page.open(ft.SnackBar(ft.Text("Objetivo eliminado")))
        self._refresh()

    @guard
    def _open_add(self) -> None:
        name = ft.TextField(label="Título", hint_text="Ej: Leer 20 páginas diarias")
        description = ft.TextField(
            label="Descripción (opcional)",
            hint_text="Ej: Reforzar el hábito de lectura",
        )
        deadline = ft.TextField(label="Plazo", hint_text="Ej: 2 semanas")
        reward = ft.TextField(label="Recompensa", hint_text="Ej: +120 XP")

        def add_goal(e: ft.ControlEvent) -> None:
            if not name.value.strip():
                name.error = "El título es obligatorio"
                name.update()
                return
            try:
                GoalService.create_goal(
                    nombre=name.value.strip(),
                    descripcion=description.value.strip(),
                    plazo=deadline.value.strip(),
                    recompensa=reward.value.strip(),
                )
            except Exception as exc:  # noqa: BLE001
                name.error = f"No se pudo guardar: {exc}"
                name.update()
                return
            self.page.close(dlg)
            self.page.open(ft.SnackBar(ft.Text("Objetivo añadido")))
            self._refresh()

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Añadir objetivo"),
            content=ft.Column(
                controls=[name, description, deadline, reward],
                tight=True,
                width=380,
                spacing=12,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.page.close(dlg)),
                ft.FilledButton("Crear", on_click=add_goal),
            ],
        )
        self.page.open(dlg)

    def render(self) -> ft.Column:
        goals = self._goals()
        next_goal = min(goals, key=lambda g: g.progreso) if goals else None

        self._active_count = ft.Text(
            str(len(goals)),
            size=theme.METRIC_VALUE_SIZE,
            weight="bold",
            color=theme.PURPLE,
        )
        self._next_goal = ft.Text(
            next_goal.nombre if next_goal else "—",
            size=24,
            weight="bold",
            color=theme.GREEN,
            max_lines=1,
            overflow=ft.TextOverflow.ELLIPSIS,
        )

        metrics = layout.metric_row(
            [
                layout.metric_card(
                    "Objetivos activos", self._active_count, theme.PURPLE,
                    icon=ft.icons.TRACK_CHANGES_ROUNDED,
                ),
                layout.metric_card(
                    "Próximo logro", self._next_goal, theme.GREEN,
                    icon=ft.icons.EMOJI_EVENTS_ROUNDED,
                ),
            ]
        )

        if goals:
            controls = [self._goal_card(g) for g in goals]
        else:
            controls = [
                layout.empty_state(
                    "Sin objetivos activos. Añade una meta para dar dirección a tus hábitos.",
                    icon=ft.icons.TRACK_CHANGES_ROUNDED,
                )
            ]
        self._list = ft.Column(controls=controls, spacing=12)

        return layout.screen(
            layout.page_header(
                "Objetivos",
                "Tus metas alineadas con hábitos sostenibles y crecimiento real.",
            ),
            metrics,
            layout.action_row(
                layout.primary_button(
                    "Añadir objetivo",
                    ft.icons.ADD_TASK_ROUNDED,
                    lambda e: self._open_add(),
                )
            ),
            self._list,
        )
