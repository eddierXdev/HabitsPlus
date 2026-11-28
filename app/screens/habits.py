"""Habits management screen for LifeOS."""

from __future__ import annotations

import flet as ft

from app.models.habit import Habit
from app.services.habit_service import HabitService
from app.services.user_service import UserService
from app.utils.errors import guard


class HabitsScreen:
    """Add, complete, and visualize habits with persistence."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self._list: ft.Column | None = None
        self._streak: ft.Text | None = None
        self._xp_today: ft.Text | None = None
        self._week_goal: ft.Text | None = None

    def _habits(self) -> list[Habit]:
        return HabitService.list_habits()

    @guard
    def _refresh(self) -> None:
        habits = self._habits()
        user = UserService.get_user()
        done_ids = HabitService.done_ids_today()
        done = [h for h in habits if h.id in done_ids]
        xp_today = sum(h.xp for h in done)

        self._list.controls = [
            self._habit_card(h, h.id in done_ids) for h in habits
        ]
        self._streak.value = f"{user.racha} días"
        self._xp_today.value = str(xp_today)
        self._week_goal.value = f"{round(len(done) / len(habits) * 100) if habits else 0}%"
        if self._list.page is not None:
            self._list.update()
            self._streak.update()
            self._xp_today.update()
            self._week_goal.update()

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

    def _habit_card(self, habit: Habit, done: bool) -> ft.Card:
        if done:
            accent = "#10B981"
            status_label = "Hecho"
            icon = ft.icons.CHECK_CIRCLE_ROUNDED
        else:
            accent = "#F59E0B"
            status_label = "Pendiente"
            icon = ft.icons.RADIO_BUTTON_UNCHECKED_ROUNDED

        return ft.Card(
            content=ft.Container(
                content=ft.Row(
                    [
                        ft.IconButton(
                            icon=icon,
                            icon_color=accent,
                            icon_size=28,
                            tooltip="Marcar hecho / deshacer",
                            on_click=lambda e, hid=habit.id: self._toggle(hid),
                        ),
                        ft.Column(
                            [
                                ft.Text(habit.nombre, weight="bold", color="#F8FAFC"),
                                ft.Text(
                                    f"Frecuencia: {habit.frecuencia} | Dificultad: {habit.dificultad} | XP: {habit.xp}",
                                    color="#CBD5E1",
                                    size=12,
                                ),
                            ],
                            spacing=2,
                            tight=True,
                            expand=True,
                        ),
                        ft.Container(
                            content=ft.Text(status_label, color=accent, size=12, weight="bold"),
                            bgcolor="#111827",
                            padding=8,
                            border_radius=10,
                        ),
                        ft.IconButton(
                            icon=ft.icons.DELETE_OUTLINE_ROUNDED,
                            icon_color="#64748B",
                            tooltip="Eliminar hábito",
                            on_click=lambda e, hid=habit.id: self._delete(hid),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=18,
                border_radius=16,
                bgcolor="#0F172A",
            ),
            elevation=1,
        )

    @guard
    def _toggle(self, habit_id: int) -> None:
        done, delta = HabitService.toggle_complete(habit_id)
        message = f"Hábito completado, +{delta} XP" if done else "Hábito desmarcado"
        self.page.open(ft.SnackBar(ft.Text(message)))
        self._refresh()

    @guard
    def _delete(self, habit_id: int) -> None:
        HabitService.delete_habit(habit_id)
        self.page.open(ft.SnackBar(ft.Text("Hábito eliminado")))
        self._refresh()

    @guard
    def _open_add(self) -> None:
        name = ft.TextField(label="Nombre", hint_text="Ej: Leer 20 minutos")
        frequency = ft.TextField(label="Frecuencia", hint_text="Ej: Diaria")
        difficulty = ft.Dropdown(
            label="Dificultad",
            options=[
                ft.dropdown.Option("Fácil"),
                ft.dropdown.Option("Media"),
                ft.dropdown.Option("Difícil"),
            ],
            value="Fácil",
        )
        xp = ft.TextField(label="XP por completar", value="10", keyboard_type=ft.KeyboardType.NUMBER)

        def add_habit(e: ft.ControlEvent) -> None:
            try:
                if not name.value.strip():
                    name.error = "El nombre es obligatorio"
                    name.update()
                    return
                try:
                    xp_value = max(0, int(xp.value or 10))
                except ValueError:
                    xp.error = "Valor numérico inválido"
                    xp.update()
                    return
                HabitService.create_habit(
                    name=name.value.strip(),
                    frequency=frequency.value.strip() or "Diaria",
                    difficulty=difficulty.value or "Fácil",
                    xp=xp_value,
                )
                self.page.close(dlg)
                self.page.open(ft.SnackBar(ft.Text("Hábito registrado")))
                self._refresh()
            except Exception as exc:  # noqa: BLE001
                name.error = f"No se pudo guardar: {exc}"
                name.update()

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("Registrar hábito"),
            content=ft.Column(
                [name, frequency, difficulty, xp],
                tight=True,
                width=360,
                spacing=12,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self.page.close(dlg)),
                ft.FilledButton("Guardar", on_click=add_habit),
            ],
        )
        self.page.open(dlg)

    def _open_history(self) -> None:
        entries = HabitService.history()
        if not entries:
            text = ft.Text("Todavía no hay hábitos completados.", color="#CBD5E1")
        else:
            rows = [
                ft.Row(
                    [
                        ft.Text(f"✓ {entry['habit']}", color="#E5E7EB", expand=True),
                        ft.Text(
                            f"{entry['fecha']} {entry['hora']}  +{entry['xp']} XP",
                            color="#A5F3FC",
                            size=12,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                )
                for entry in entries
            ]
            text = ft.Column(rows, spacing=8)

        dlg = ft.AlertDialog(
            title=ft.Text("Historial de hábitos completados"),
            content=ft.Container(text, width=460),
            actions=[
                ft.TextButton("Cerrar", on_click=lambda e: self.page.close(dlg)),
            ],
        )
        self.page.open(dlg)

    def render(self) -> ft.Column:
        habits = self._habits()
        user = UserService.get_user()
        done_ids = HabitService.done_ids_today()
        done = [h for h in habits if h.id in done_ids]
        xp_today = sum(h.xp for h in done)

        self._streak = ft.Text(f"{user.racha} días", size=28, weight="bold", color="#F59E0B")
        self._xp_today = ft.Text(str(xp_today), size=28, weight="bold", color="#14B8A6")
        self._week_goal = ft.Text(
            f"{round(len(done) / len(habits) * 100) if habits else 0}%",
            size=28,
            weight="bold",
            color="#10B981",
        )

        self._list = ft.Column(spacing=12)
        self._list.controls = [
            self._habit_card(h, h.id in done_ids) for h in habits
        ]

        return ft.Column(
            controls=[
                ft.Text("Hábitos", size=30, weight="bold", color="#F8FAFC"),
                ft.Text(
                    "Tu sistema de consistencia entrenado para ganar XP cada día.",
                    color="#A5F3FC",
                ),
                ft.Row(
                    controls=[
                        self._metric_card("Racha", self._streak, "#F59E0B"),
                        self._metric_card("XP hoy", self._xp_today, "#14B8A6"),
                        self._metric_card("Meta hoy", self._week_goal, "#10B981"),
                    ],
                    wrap=True,
                    spacing=12,
                    run_spacing=12,
                ),
                ft.Row(
                    controls=[
                        ft.ElevatedButton(
                            "Registrar hábito",
                            icon=ft.icons.ADD_ROUNDED,
                            style=ft.ButtonStyle(color="#0F172A", bgcolor="#A5F3FC"),
                            on_click=lambda e: self._open_add(),
                        ),
                        ft.OutlinedButton("Ver historial", icon=ft.icons.HISTORY, on_click=lambda e: self._open_history()),
                    ],
                    spacing=12,
                ),
                self._list,
            ],
            spacing=18,
            expand=True,
        )