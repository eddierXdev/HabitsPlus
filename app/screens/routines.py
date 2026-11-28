"""Routines screen for LifeOS."""

from __future__ import annotations

import flet as ft

from app.models.routine import Routine
from app.services.routine_service import RoutineService
from app.utils.errors import guard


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
        self._list.controls = [self._routine_card(r) for r in routines]
        done = sum(1 for r in routines if r.hecho)
        self._blocks_today.value = str(len(routines))
        self._efficiency.value = f"{round(done / len(routines) * 100) if routines else 0}%"
        if self._list.page is not None:
            self._list.update()
            self._blocks_today.update()
            self._efficiency.update()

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

    def _routine_card(self, routine: Routine) -> ft.Card:
        done = bool(routine.hecho)
        color = "#10B981" if done else "#94A3B8"
        status = "Hecho" if done else "Pendiente"
        return ft.Card(
            content=ft.Container(
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Text(routine.hora, size=18, weight="bold", color="#A5F3FC"),
                                ft.Row(
                                    [
                                        ft.Container(
                                            content=ft.Text(status, color=color, size=11, weight="bold"),
                                            bgcolor="#111827",
                                            padding=7,
                                            border_radius=12,
                                        ),
                                        ft.IconButton(
                                            icon=ft.icons.SCHEDULE_ROUNDED if not done else ft.icons.CHECK_CIRCLE_ROUNDED,
                                            icon_color=color,
                                            tooltip="Marcar hecho / deshacer",
                                            on_click=lambda e, rid=routine.id: self._toggle(rid),
                                        ),
                                        ft.IconButton(
                                            icon=ft.icons.DELETE_OUTLINE_ROUNDED,
                                            icon_color="#64748B",
                                            tooltip="Eliminar rutina",
                                            on_click=lambda e, rid=routine.id: self._delete(rid),
                                        ),
                                    ],
                                    spacing=4,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Text(routine.nombre, size=18, weight="bold", color="#F8FAFC"),
                        ft.Text(routine.categoria, size=12, color="#CBD5E1"),
                    ],
                    spacing=8,
                ),
                padding=18,
                border_radius=16,
                bgcolor="#0F172A",
            ),
            elevation=1,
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
                [name, category, time],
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

        self._blocks_today = ft.Text(str(len(routines)), size=28, weight="bold", color="#7C3AED")
        self._efficiency = ft.Text(
            f"{round(done / len(routines) * 100) if routines else 0}%",
            size=28,
            weight="bold",
            color="#22C55E",
        )
        self._list = ft.Column(spacing=12)
        self._list.controls = [self._routine_card(r) for r in routines]

        return ft.Column(
            controls=[
                ft.Text("Rutinas", size=30, weight="bold", color="#F8FAFC"),
                ft.Text(
                    "Diseña tu día para que cada bloque apoye tu energía y tus metas.",
                    color="#A5F3FC",
                ),
                ft.Row(
                    controls=[
                        self._metric_card("Bloques hoy", self._blocks_today, "#7C3AED"),
                        self._metric_card("Eficiencia", self._efficiency, "#22C55E"),
                    ],
                    wrap=True,
                    spacing=12,
                    run_spacing=12,
                ),
                ft.Row(
                    controls=[
                        ft.ElevatedButton(
                            "Nueva rutina",
                            icon=ft.icons.ADD_ROUNDED,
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