"""Dashboard data aggregation service."""

from __future__ import annotations

from dataclasses import dataclass

from app.services.goal_service import GoalService
from app.services.habit_service import HabitService
from app.services.routine_service import RoutineService
from app.services.user_service import UserService


@dataclass
class DashboardSnapshot:
    level: int
    xp: int
    streak: int
    habits_today: list[str]
    pending_routines: list[str]
    goals: list[str]
    motivation: str
    progress: int

    def summary(self) -> str:
        """Return a user-friendly executive summary for the dashboard."""
        streak = "1 día" if self.streak == 1 else f"{self.streak} días"
        return (
            f"Nivel {self.level} | XP {self.xp} | Racha {streak} | "
            f"Objetivos {len(self.goals)} | Progreso {self.progress}%"
        )


class DashboardService:
    """Build a live dashboard snapshot from the database."""

    @staticmethod
    def build_snapshot() -> DashboardSnapshot:
        habits = HabitService.list_habits()
        done_ids = HabitService.done_ids_today()
        done_today = [h for h in habits if h.id in done_ids]
        routines = RoutineService.list_routines()
        goals = GoalService.list_goals()
        user = UserService.get_user()

        progress = round(len(done_today) / len(habits) * 100) if habits else 0

        return DashboardSnapshot(
            level=user.nivel,
            xp=user.experiencia,
            streak=user.racha,
            habits_today=[h.nombre for h in done_today],
            pending_routines=[r.nombre for r in routines if not r.hecho],
            goals=[g.nombre for g in goals],
            motivation=(
                "Mantén la constancia; cada sesión suma puntos a tu futuro."
            ),
            progress=progress,
        )