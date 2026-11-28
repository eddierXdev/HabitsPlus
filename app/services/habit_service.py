"""Habit domain service."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from sqlalchemy import func, select

from app.database.database import get_session
from app.models.completed_habit import CompletedHabit
from app.models.habit import Habit
from app.services.user_service import UserService


class HabitService:
    """CRUD and completion operations for habits, backed by SQLite."""

    @staticmethod
    def create_habit(name: str, frequency: str, difficulty: str, xp: int) -> Habit:
        habit = Habit(nombre=name, frecuencia=frequency, dificultad=difficulty, xp=xp)
        with get_session() as session:
            session.add(habit)
            session.flush()
            session.refresh(habit)
            return habit

    @staticmethod
    def list_habits() -> list[Habit]:
        with get_session() as session:
            return list(session.execute(select(Habit).order_by(Habit.id)).scalars())

    @staticmethod
    def delete_habit(habit_id: int) -> None:
        with get_session() as session:
            session.execute(
                CompletedHabit.__table__.delete().where(
                    CompletedHabit.habit_id == habit_id
                )
            )
            habit = session.get(Habit, habit_id)
            if habit is not None:
                session.delete(habit)

    @staticmethod
    def is_done_today(habit_id: int, day: date | None = None) -> bool:
        day = day or date.today()
        with get_session() as session:
            return (
                session.execute(
                    select(CompletedHabit).filter_by(habit_id=habit_id, fecha=day)
                ).first()
                is not None
            )

    @staticmethod
    def done_ids_today(day: date | None = None) -> set[int]:
        """Return the ids of habits completed on `day` in a single query."""
        day = day or date.today()
        with get_session() as session:
            return set(
                session.execute(
                    select(CompletedHabit.habit_id).filter_by(fecha=day)
                ).scalars()
            )

    @staticmethod
    def toggle_complete(habit_id: int) -> tuple[bool, int]:
        """Toggle today's completion and return (done_now, xp_delta)."""
        today = date.today()
        with get_session() as session:
            habit = session.get(Habit, habit_id)
            if habit is None:
                raise ValueError("Hábito no encontrado")
            existing = session.execute(
                select(CompletedHabit).filter_by(habit_id=habit_id, fecha=today)
            ).scalar_one_or_none()
            if existing is not None:
                session.delete(existing)
                delta = -habit.xp
            else:
                session.add(
                    CompletedHabit(habit_id=habit_id, fecha=today, hora=datetime.now())
                )
                delta = habit.xp
            # Flush so the streak recalculation sees the new completion, then
            # commit the completion and the XP change in the same transaction.
            session.flush()
            UserService.add_xp(delta, session=session)
        return existing is None, delta

    @staticmethod
    def history(limit: int = 20) -> list[dict[str, str]]:
        """Return the most recent completed-habit entries."""
        with get_session() as session:
            rows = session.execute(
                select(CompletedHabit, Habit)
                .join(Habit, Habit.id == CompletedHabit.habit_id)
                .order_by(CompletedHabit.fecha.desc(), CompletedHabit.id.desc())
                .limit(limit)
            ).all()
            return [
                {
                    "habit": habit.nombre,
                    "fecha": done.fecha.strftime("%d/%m/%Y"),
                    "hora": done.hora.strftime("%H:%M"),
                    "xp": habit.xp,
                }
                for done, habit in rows
            ]

    @staticmethod
    def completions_by_day(days: int) -> list[tuple[date, int]]:
        """Return (date, completed_count) tuples for the last `days` days."""
        with get_session() as session:
            rows = session.query(
                CompletedHabit.fecha, func.count(CompletedHabit.id)
            ).group_by(CompletedHabit.fecha).all()
        counts = {day: total for day, total in rows}
        today = date.today()
        return [
            (today - timedelta(days=i), counts.get(today - timedelta(days=i), 0))
            for i in range(days)
        ]

    @staticmethod
    def total_completions() -> int:
        with get_session() as session:
            return session.query(func.count(CompletedHabit.id)).scalar() or 0

    @staticmethod
    def complete_habit(habit: Habit) -> int:
        return habit.xp if habit.xp > 0 else 10

    @staticmethod
    def formatted_time_now() -> str:
        return datetime.now().strftime("%H:%M")