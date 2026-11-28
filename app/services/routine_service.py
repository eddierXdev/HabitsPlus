"""Routine domain service."""

from __future__ import annotations

from sqlalchemy import select

from app.database.database import get_session
from app.models.routine import Routine


class RoutineService:
    """CRUD and completion operations for routines, backed by SQLite."""

    @staticmethod
    def create_routine(nombre: str, categoria: str, hora: str) -> Routine:
        routine = Routine(
            nombre=nombre,
            categoria=categoria,
            hora=hora or "08:00",
            color="#A5F3FC",
            icono="schedule",
        )
        with get_session() as session:
            session.add(routine)
            session.flush()
            session.refresh(routine)
            return routine

    @staticmethod
    def list_routines() -> list[Routine]:
        with get_session() as session:
            return list(session.execute(select(Routine).order_by(Routine.hora)).scalars())

    @staticmethod
    def toggle_done(routine_id: int) -> bool:
        with get_session() as session:
            routine = session.get(Routine, routine_id)
            if routine is None:
                return False
            routine.hecho = not routine.hecho
            return routine.hecho

    @staticmethod
    def delete_routine(routine_id: int) -> None:
        with get_session() as session:
            routine = session.get(Routine, routine_id)
            if routine is not None:
                session.delete(routine)