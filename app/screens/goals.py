"""Goals and milestones screen for LifeOS."""

from __future__ import annotations

import flet as ft

from app.models.goal import Goal
from app.services.goal_service import GoalService
from app.utils.errors import guard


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
        self._list.controls = [self._goal_card(g) for g in goals]
        active = len(goals)
        self._active_count.value = str(active)
        next_goal = min(goals, key=lambda g: g.progreso) if goals else None
        self._next_goal.value = next_goal.nombre if next_goal else "Sin objetivos"
        if self._list.page is not None:
            self._list.update()
            self._active_count.update()
            self._next_goal.update()

    def _metric_card(self, title: str, value: ft.Text, accent: str) -> ft.Card:
        return ft.Card(
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Text(title, size=12, color="#A0AEC0"),
                        value,
                    ],
                    tight=True,
                ),
                padding=20,
                border_radius=16,
                bgcolor="#111827",
            ),
            elevation=1,
        )

    def _goal_card(self, goal: Goal) -> ft.Card:
        return ft.Card(
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Text(goal.nombre, size=18, weight="bold", color="#F8FAFC", expand=True),
                                ft.Text(
                                    goal.recompensa or "+0 XP",
                                    size=12,
                                    color="#A5F3FC",
                                    weight="bold",
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Text(
                            f"Plazo: {goal.plazo or 'Sin fecha'}" + (f" · {goal.descripcion}" if goal.descripcion else ""),
                            color="#CBD5E1",
                            size=12,
                        ),
                        ft.ProgressBar(
                            value=goal.progreso / 100,
                            color="#22C55E",
                            bgcolor="#1F2937",
                        ),
                        ft.Row(
                            [
                                ft.Text(f"Progreso: {goal.progreso}%", color="#D1FAE5", size=12, expand=True),
                                ft.IconButton(
                                    icon=ft.icons.REMOVE_CIRCLE_OUTLINE_ROUNDED,
                                    icon_color="#94A3B8",
                                    tooltip="Restar 10%",
                                    on_click=lambda e, gid=goal.id: self._adjust(gid, -10),
                                ),
                                ft.IconButton(
                                    icon=ft.icons.ADD_CIRCLE_OUTLINE_ROUNDED,
                                    icon_color="#22C55E",
                                    tooltip="Sumar 10%",
                                    on_click=lambda e, gid=goal.id: self._adjust(gid, 10),
                                ),
                                ft.IconButton(
                                    icon=ft.icons.DELETE_OUTLINE_ROUNDED,
                                    icon_color="#64748B",
                                    tooltip="Eliminar objetivo",
                                    on_click=lambda e, gid=goal.id: self._delete(gid),
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                    ],
                    spacing=10,
                ),
                padding=18,
                border_radius=16,
                bgcolor="#0F172A",
            ),
            elevation=1,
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
        description = ft.TextField(label="Descripción (opcional)", hint_text="Ej: Reforzar el hábito de lectura")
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
                [name, description, deadline, reward],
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

        self._active_count = ft.Text(str(len(goals)), size=28, weight="bold", color="#7C3AED")
        self._next_goal = ft.Text(
            next_goal.nombre if next_goal else "—",
            size=24,
            weight="bold",
            color="#10B981",
        )
        self._list = ft.Column(spacing=12)
        self._list.controls = [self._goal_card(g) for g in goals]

        return ft.Column(
            controls=[
                ft.Text("Objetivos", size=30, weight="bold", color="#F8FAFC"),
                ft.Text(
                    "Tus metas alineadas con hábitos sostenibles y crecimiento real.",
                    color="#A5F3FC",
                ),
                ft.Row(
                    controls=[
                        self._metric_card("Objetivos activos", self._active_count, "#7C3AED"),
                        self._metric_card("Próximo logro", self._next_goal, "#10B981"),
                    ],
                    wrap=True,
                    spacing=12,
                    run_spacing=12,
                ),
                ft.Row(
                    controls=[
                        ft.ElevatedButton(
                            "Añadir objetivo",
                            icon=ft.icons.ADD_TASK_ROUNDED,
                            style=ft.ButtonStyle(color="#0F172A", bgcolor="#A5F3FC"),
                            on_click=lambda e: self._open_add(),
                        ),
                    ],
                    spacing=12,
                ),
                self._list,
            ],
            spacing=18,
            expand=True,
        )