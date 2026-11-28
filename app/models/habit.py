"""Habit model."""

from __future__ import annotations

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class Habit(Base):
    __tablename__ = "habitos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String(150), nullable=False)
    frecuencia: Mapped[str] = mapped_column(String(50), nullable=False)
    dificultad: Mapped[str] = mapped_column(String(50), nullable=False)
    xp: Mapped[int] = mapped_column(Integer, default=0)
