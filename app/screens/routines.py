"""Routines screen for LifeOS."""

from __future__ import annotations

import flet as ft

from app.models.routine import Routine
from app.services.routine_service import RoutineService
from app.utils.errors import guard
from app.widgets import layout, theme


class RoutinesScreen:
    """Add, complete, and visualize daily routine blocks."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self._list: ft.Column | None = None
        self._blocks_today: ft.Text | None = None
        self._efficiency: ft.Text | None = None

    def _routines(self) -> list[Routine]:
        return RoutineService.list_routines()

    @guard
    def _refresh(self) -> None:
        routines = self._routines()
        if routines:
            self._list.controls = [self._routine_card(r) for r in routines]
        else:
            self._list.controls = [
                layout.empty_state(
                    "No hay rutinas todavía. Diseña tu primer bloque del día.",
                    icon=ft.icons.SCHEDULE_ROUNDED,
                )
            ]
        done = sum(1 for r in routines if r.hecho)
        self._blocks_today.value = str(len(routines))
        self._efficiency.value = f"{round(done / len(routines) * 100) if routines else 0}%"
        if self._list.page is not None:
            self._list.update()
            self._blocks_today.update()
            self._efficiency.update()

    def _routine_card(self, routine: Routine) -> ft.Container:
        done = bool(routine.hecho)
        color = theme.GREEN if done else theme.TEXT_MUTED
        status = "Hecho" if done else "Pendiente"
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Text(
                            routine.hora,
                            size=15,
                            weight="bold",
                            color=theme.ACCENT_SOFT,
                        ),
                        padding=ft.padding.symmetric(horizontal=10, vertical=6),
                        bgcolor=theme.SURFACE_ALT,
                        border_radius=theme.RADIUS_SM,
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                routine.nombre,
                                size=16,
                                weight="bold",
                                color=theme.TEXT,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Text(
                                routine.categoria,
                                size=12,
                                color=theme.TEXT_SOFT,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                        ],
                        spacing=2,
                        tight=True,
                        expand=True,
                    ),
                    layout.status_pill(status, color),
                    ft.IconButton(
                        icon=(
                            ft.icons.SCHEDULE_ROUNDED
                            if not done
                            else ft.icons.CHECK_CIRCLE_ROUNDED
                        ),
                        icon_color=color,
                        tooltip="Marcar hecho / deshacer",
                        on_click=lambda e, rid=routine.id: self._toggle(rid),
                    ),
                    ft.IconButton(
                        icon=ft.icons.DELETE_OUTLINE_ROUNDED,
                        icon_color=theme.TEXT_FAINT,
                        tooltip="Eliminar rutina",
                        on_click=lambda e, rid=routine.id: self._delete(rid),
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=theme.GAP,
            bgcolor=theme.SURFACE,
            border=ft.border.all(1, theme.BORDER),
            border_radius=theme.RADIUS,
        )

    @guard
    def _toggle(self, routine_id: int) -> None:
        done = RoutineService.toggle_done(routine_id)
        self.page.open(
            ft.SnackBar(ft.Text("Rutina completada" if done else "Rutina desmarcada"))
        )
        self._refresh()

    @guard
    def _delete(self, routine_id: int) -> None:
        RoutineService.delete_routine(routine_id)
        self.page.open(ft.SnackBar(ft.Text("Rutina eliminada")))
        self._refresh()

    @guard
    def _open_add(self) -> None:
        name = ft.TextField(label="Nombre", hint_text="Ej: Plan de estudio")
        category = ft.TextField(label="Categoría", hint_text="Ej: Trabajo")
        time = ft.TextField(label="Hora", hint_text="Ej: 08:00")

        def add_routine(e: ft.ControlEvent) -> None:
            if not name.value.strip():
                name.error = "El nombre es obligatorio"
                name.update()
                return
            try:
                RoutineService.create_routine(
                    nombre=name.value.strip(),
                    categoria=category.value.strip() or "General",
                    hora=time.value.strip() or "08:00",
                )
            except Exception as exc:  # noqa: BLE001
                name.error = f"No se pudo guardar: {exc}"
                name.update()
                return
            self.page.close(dlg)
            self.page.open(ft.SnackBar(ft.Text("Rutina creada")))
            self._refresh()

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Nueva rutina"),
            content=ft.Column(
                controls=[name, category, time],
                tight=True,
                width=360,
                spacing=12,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.page.close(dlg)),
                ft.FilledButton("Crear", on_click=add_routine),
            ],
        )
        self.page.open(dlg)

    def render(self) -> ft.Column:
        routines = self._routines()
        done = sum(1 for r in routines if r.hecho)

        self._blocks_today = ft.Text(
            str(len(routines)),
            size=theme.METRIC_VALUE_SIZE,
            weight="bold",
            color=theme.PURPLE,
        )
        self._efficiency = ft.Text(
            f"{round(done / len(routines) * 100) if routines else 0}%",
            size=theme.METRIC_VALUE_SIZE,
            weight="bold",
            color=theme.GREEN_BRIGHT,
        )

        metrics = layout.metric_row(
            [
                layout.metric_card(
                    "Bloques hoy", self._blocks_today, theme.PURPLE,
                    icon=ft.icons.VIEW_TIMELINE_ROUNDED,
                ),
                layout.metric_card(
                    "Eficiencia", self._efficiency, theme.GREEN_BRIGHT,
                    icon=ft.icons.SPEED_ROUNDED,
                ),
            ]
        )

        if routines:
            controls = [self._routine_card(r) for r in routines]
        else:
            controls = [
                layout.empty_state(
                    "No hay rutinas todavía. Diseña tu primer bloque del día.",
                    icon=ft.icons.SCHEDULE_ROUNDED,
                )
            ]
        self._list = ft.Column(controls=controls, spacing=12)

        return layout.screen(
            layout.page_header(
                "Rutinas",
                "Diseña tu día para que cada bloque apoye tu energía y tus metas.",
            ),
            metrics,
            layout.action_row(
                layout.primary_button(
                    "Nueva rutina",
                    ft.icons.ADD_ROUNDED,
                    lambda e: self._open_add(),
                )
            ),
            self._list,
        )
