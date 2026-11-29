"""Habits management screen for LifeOS."""

from __future__ import annotations

import flet as ft

from app.models.habit import Habit
from app.services.habit_service import HabitService
from app.services.user_service import UserService
from app.utils.errors import guard
from app.widgets import layout, theme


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

        if habits:
            self._list.controls = [
                self._habit_card(h, h.id in done_ids) for h in habits
            ]
        else:
            self._list.controls = [
                layout.empty_state(
                    "Aún no tienes hábitos. Crea el primero para empezar a ganar XP.",
                    icon=ft.icons.CHECKLIST_ROUNDED,
                )
            ]
        self._streak.value = layout.days_label(user.racha)
        self._xp_today.value = str(xp_today)
        self._week_goal.value = f"{round(len(done) / len(habits) * 100) if habits else 0}%"
        if self._list.page is not None:
            self._list.update()
            self._streak.update()
            self._xp_today.update()
            self._week_goal.update()

    def _habit_card(self, habit: Habit, done: bool) -> ft.Container:
        if done:
            accent = theme.GREEN
            status_label = "Hecho"
            icon = ft.icons.CHECK_CIRCLE_ROUNDED
        else:
            accent = theme.AMBER
            status_label = "Pendiente"
            icon = ft.icons.RADIO_BUTTON_UNCHECKED_ROUNDED

        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.IconButton(
                        icon=icon,
                        icon_color=accent,
                        icon_size=28,
                        tooltip="Marcar hecho / deshacer",
                        on_click=lambda e, hid=habit.id: self._toggle(hid),
                    ),
                    ft.Column(
                        controls=[
                            ft.Text(
                                habit.nombre,
                                weight="bold",
                                color=theme.TEXT,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Text(
                                f"Frecuencia: {habit.frecuencia} | "
                                f"Dificultad: {habit.dificultad} | XP: {habit.xp}",
                                color=theme.TEXT_SOFT,
                                size=12,
                                max_lines=2,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                        ],
                        spacing=2,
                        tight=True,
                        expand=True,
                    ),
                    layout.status_pill(status_label, accent),
                    ft.IconButton(
                        icon=ft.icons.DELETE_OUTLINE_ROUNDED,
                        icon_color=theme.TEXT_FAINT,
                        tooltip="Eliminar hábito",
                        on_click=lambda e, hid=habit.id: self._delete(hid),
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
        xp = ft.TextField(
            label="XP por completar",
            value="10",
            keyboard_type=ft.KeyboardType.NUMBER,
        )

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
                controls=[name, frequency, difficulty, xp],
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
            text = ft.Text(
                "Todavía no hay hábitos completados.",
                color=theme.TEXT_SOFT,
            )
        else:
            rows = [
                ft.Row(
                    controls=[
                        ft.Text(
                            f"✓ {entry['habit']}",
                            color=theme.TEXT_STRONG,
                            expand=True,
                            max_lines=1,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Text(
                            f"{entry['fecha']} {entry['hora']}  +{entry['xp']} XP",
                            color=theme.ACCENT_SOFT,
                            size=12,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                )
                for entry in entries
            ]
            text = ft.Column(controls=rows, spacing=8, scroll=ft.ScrollMode.AUTO)

        dlg = ft.AlertDialog(
            title=ft.Text("Historial de hábitos completados"),
            content=ft.Container(text, width=460, height=360),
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

        self._streak = ft.Text(
            layout.days_label(user.racha),
            size=theme.METRIC_VALUE_SIZE,
            weight="bold",
            color=theme.AMBER,
        )
        self._xp_today = ft.Text(
            str(xp_today),
            size=theme.METRIC_VALUE_SIZE,
            weight="bold",
            color=theme.TEAL,
        )
        self._week_goal = ft.Text(
            f"{round(len(done) / len(habits) * 100) if habits else 0}%",
            size=theme.METRIC_VALUE_SIZE,
            weight="bold",
            color=theme.GREEN,
        )

        metrics = layout.metric_row(
            [
                layout.metric_card(
                    "Racha", self._streak, theme.AMBER,
                    icon=ft.icons.LOCAL_FIRE_DEPARTMENT_ROUNDED,
                ),
                layout.metric_card(
                    "XP hoy", self._xp_today, theme.TEAL,
                    icon=ft.icons.AUTO_AWESOME_ROUNDED,
                ),
                layout.metric_card(
                    "Meta hoy", self._week_goal, theme.GREEN,
                    icon=ft.icons.FLAG_ROUNDED,
                ),
            ]
        )

        if habits:
            controls = [self._habit_card(h, h.id in done_ids) for h in habits]
        else:
            controls = [
                layout.empty_state(
                    "Aún no tienes hábitos. Crea el primero para empezar a ganar XP.",
                    icon=ft.icons.CHECKLIST_ROUNDED,
                )
            ]
        self._list = ft.Column(controls=controls, spacing=12)

        return layout.screen(
            layout.page_header(
                "Hábitos",
                "Tu sistema de consistencia entrenado para ganar XP cada día.",
            ),
            metrics,
            layout.action_row(
                layout.primary_button(
                    "Registrar hábito",
                    ft.icons.ADD_ROUNDED,
                    lambda e: self._open_add(),
                ),
                layout.secondary_button(
                    "Ver historial",
                    ft.icons.HISTORY,
                    lambda e: self._open_history(),
                ),
            ),
            self._list,
        )
