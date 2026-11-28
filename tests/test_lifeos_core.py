from datetime import date, datetime, timedelta

import flet as ft

from app.ai.base import AIService
from app.ai.providers import GeminiFreeProvider
from app.database.database import get_session
from app.models.completed_habit import CompletedHabit
from app.screens.profile import ProfileScreen
from app.screens.statistics import StatisticsScreen
from app.services.dashboard_service import DashboardService
from app.services.experience_service import ExperienceService
from app.services.goal_service import GoalService
from app.services.habit_service import HabitService
from app.services.routine_service import RoutineService
from app.services.user_service import UserService


class _StubPage:
    """Minimal Page stand-in so screens can render without a Flet runtime."""

    def __init__(self) -> None:
        self.opened: list = []

    def open(self, control) -> None:
        self.opened.append(control)

    def close(self, control) -> None:
        pass

    def update(self) -> None:
        pass


def _texts(control) -> list[str]:
    """Recursively collect every Text value from a control tree."""
    found: list[str] = []
    if isinstance(control, ft.Text):
        found.append(str(control.value or ""))
    content = getattr(control, "content", None)
    if content is not None:
        found.extend(_texts(content))
    for child in getattr(control, "controls", None) or []:
        found.extend(_texts(child))
    return found


def test_experience_calculation():
    assert ExperienceService.calculate_level(430) == 5
    assert ExperienceService.xp_for_habit("leer") == 20


def test_habit_service_completion():
    habit = HabitService.create_habit("Programar", "Diaria", "Media", 40)
    assert habit.nombre == "Programar"
    assert HabitService.complete_habit(habit) == 40


def test_ai_service_provider():
    ai_service = AIService(GeminiFreeProvider())
    response = ai_service.get_motivation("constancia")
    assert "Gemini Free" in response
    assert "constancia" in response.lower()


def test_dashboard_summary():
    snapshot = DashboardService.build_snapshot()
    summary = snapshot.summary()
    assert "nivel" in summary.lower()
    assert "objetivos" in summary.lower()
    assert "racha" in summary.lower()


def test_habit_workflow_persists():
    habit = HabitService.create_habit("Leer", "Diaria", "Fácil", 10)
    assert HabitService.list_habits()
    assert not HabitService.is_done_today(habit.id)

    done, delta = HabitService.toggle_complete(habit.id)
    assert done is True
    assert delta == 10
    assert HabitService.is_done_today(habit.id)
    assert HabitService.total_completions() == 1

    undone, _ = HabitService.toggle_complete(habit.id)
    assert undone is False
    HabitService.delete_habit(habit.id)
    assert habit.id not in [h.id for h in HabitService.list_habits()]


def test_done_ids_today_helper():
    habit = HabitService.create_habit("Ids", "Diaria", "Fácil", 10)
    assert habit.id not in HabitService.done_ids_today()
    HabitService.toggle_complete(habit.id)
    assert habit.id in HabitService.done_ids_today()


def test_routine_and_goal_workflow():
    routine = RoutineService.create_routine("Estudio", "Trabajo", "09:00")
    assert RoutineService.toggle_done(routine.id) is True
    assert routine.id in [r.id for r in RoutineService.list_routines()]
    RoutineService.delete_routine(routine.id)
    assert routine.id not in [r.id for r in RoutineService.list_routines()]

    goal = GoalService.create_goal("Meta", "Descripción", "1 semana", "+50 XP")
    assert GoalService.update_progress(goal.id, 30) == 30
    assert GoalService.update_progress(goal.id, 20) == 50
    GoalService.delete_goal(goal.id)
    assert not GoalService.list_goals()


def test_goal_progress_is_clamped():
    goal = GoalService.create_goal("Clamp", "Descripción", "1 día", "+10 XP")
    assert GoalService.update_progress(goal.id, 150) == 100
    assert GoalService.update_progress(goal.id, -500) == 0
    GoalService.delete_goal(goal.id)


def test_streak_counts_consecutive_days():
    habit = HabitService.create_habit("Racha", "Diaria", "Fácil", 10)
    today = date.today()
    with get_session() as session:
        for offset in range(3):
            session.add(
                CompletedHabit(
                    habit_id=habit.id,
                    fecha=today - timedelta(days=offset),
                    hora=datetime.now(),
                )
            )
    assert UserService.get_user().racha == 3


def test_profile_reflects_new_xp():
    screen = ProfileScreen(_StubPage())
    screen.render()

    habit = HabitService.create_habit("Perfil", "Diaria", "Fácil", 30)
    HabitService.toggle_complete(habit.id)

    rendered = screen.render()
    assert any("30 XP" in text for text in _texts(rendered))


def test_toggle_updates_xp_and_completion_atomically():
    habit = HabitService.create_habit("Atomic", "Diaria", "Fácil", 25)

    done, delta = HabitService.toggle_complete(habit.id)
    assert done is True
    assert delta == 25
    assert HabitService.is_done_today(habit.id)
    assert UserService.get_user().experiencia == 25

    undone, delta = HabitService.toggle_complete(habit.id)
    assert undone is False
    assert delta == -25
    assert not HabitService.is_done_today(habit.id)
    assert UserService.get_user().experiencia == 0


def test_schema_outdated_detection():
    from sqlalchemy import create_engine, inspect

    from app.database.database import Base, _schema_is_outdated

    old_engine = create_engine("sqlite:///:memory:")
    with old_engine.begin() as connection:
        connection.exec_driver_sql(
            "CREATE TABLE rutinas (id INTEGER PRIMARY KEY, nombre TEXT)"
        )
    old_inspector = inspect(old_engine)
    assert _schema_is_outdated(
        old_inspector, set(old_inspector.get_table_names())
    ) is True
    old_engine.dispose()

    current_engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=current_engine)
    current_inspector = inspect(current_engine)
    assert _schema_is_outdated(
        current_inspector, set(current_inspector.get_table_names())
    ) is False
    current_engine.dispose()


def test_guard_swallows_handler_errors(monkeypatch):
    from app.utils.errors import guard

    monkeypatch.setattr("app.utils.errors.traceback.print_exc", lambda: None)
    page = _StubPage()

    class Screen:
        def __init__(self) -> None:
            self.page = page

        @guard
        def boom(self) -> None:
            raise RuntimeError("boom")

    assert Screen().boom() is None
    assert len(page.opened) == 1
    assert isinstance(page.opened[0], ft.SnackBar)


def test_statistics_screen_renders():
    habit = HabitService.create_habit("Stats", "Diaria", "Fácil", 10)
    HabitService.toggle_complete(habit.id)

    rendered = StatisticsScreen(_StubPage()).render()
    texts = _texts(rendered)
    assert any("Completados" in text for text in texts)
    assert any("Racha" in text for text in texts)
