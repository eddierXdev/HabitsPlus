"""User profile service: level, XP, streaks."""

from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.database.database import get_session
from app.models.completed_habit import CompletedHabit
from app.models.user import User
from app.services.experience_service import ExperienceService


class UserService:
    """Read and mutate the single player profile stored in SQLite."""

    @staticmethod
    def get_user() -> User:
        with get_session() as session:
            user = UserService._get_or_create(session)
            UserService._recalc(session, user)
            return user

    @staticmethod
    def add_xp(delta: int, session: Session | None = None) -> None:
        """Add XP, optionally inside a caller-owned transaction.

        Passing a session lets callers commit the XP change atomically with
        the action that produced it (for example, completing a habit).
        """
        if session is not None:
            user = UserService._get_or_create(session)
            user.experiencia = max(0, (user.experiencia or 0) + delta)
            UserService._recalc(session, user)
            return
        with get_session() as own_session:
            user = UserService._get_or_create(own_session)
            user.experiencia = max(0, (user.experiencia or 0) + delta)
            UserService._recalc(own_session, user)

    @staticmethod
    def add_coins(amount: int, session: Session | None = None) -> None:
        if session is not None:
            user = UserService._get_or_create(session)
            user.monedas = max(0, (user.monedas or 0) + amount)
            return
        with get_session() as own_session:
            user = UserService._get_or_create(own_session)
            user.monedas = max(0, (user.monedas or 0) + amount)

    @staticmethod
    def _get_or_create(session: Session) -> User:
        user = session.query(User).first()
        if user is None:
            user = User(nombre="Eddier")
            session.add(user)
            session.flush()
        return user

    @staticmethod
    def _recalc(session: Session, user: User) -> None:
        user.nivel = ExperienceService.calculate_level(user.experiencia)
        user.racha = UserService._compute_streak(session)

    @staticmethod
    def _compute_streak(session: Session) -> int:
        dates = {row[0] for row in session.query(CompletedHabit.fecha).distinct()}
        streak = 0
        cursor = date.today()
        if cursor not in dates:
            cursor -= timedelta(days=1)
        while cursor in dates:
            streak += 1
            cursor -= timedelta(days=1)
        return streak