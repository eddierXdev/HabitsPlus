"""Goal domain service."""

from __future__ import annotations

from sqlalchemy import select

from app.database.database import get_session
from app.models.goal import Goal


class GoalService:
    """CRUD and progress operations for goals, backed by SQLite."""

    @staticmethod
    def create_goal(nombre: str, descripcion: str, plazo: str, recompensa: str) -> Goal:
        goal = Goal(
            nombre=nombre,
            descripcion=descripcion,
            plazo=plazo or "",
            recompensa=recompensa or "",
        )
        with get_session() as session:
            session.add(goal)
            session.flush()
            session.refresh(goal)
            return goal

    @staticmethod
    def list_goals() -> list[Goal]:
        with get_session() as session:
            return list(session.execute(select(Goal).order_by(Goal.id)).scalars())

    @staticmethod
    def update_progress(goal_id: int, delta: int) -> int:
        with get_session() as session:
            goal = session.get(Goal, goal_id)
            if goal is None:
                return 0
            goal.progreso = max(0, min(100, goal.progreso + delta))
            return goal.progreso

    @staticmethod
    def delete_goal(goal_id: int) -> None:
        with get_session() as session:
            goal = session.get(Goal, goal_id)
            if goal is not None:
                session.delete(goal)