"""Statistics model."""

from __future__ import annotations

from datetime import date

from sqlalchemy import Date, Float, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class Statistics(Base):
    __tablename__ = "estadisticas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    habitos_realizados: Mapped[int] = mapped_column(Integer, default=0)
    tiempo_estudiado: Mapped[float] = mapped_column(Float, default=0.0)
    calorias: Mapped[int] = mapped_column(Integer, default=0)
    agua: Mapped[int] = mapped_column(Integer, default=0)
    pasos: Mapped[int] = mapped_column(Integer, default=0)
