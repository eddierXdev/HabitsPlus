"""Routine model."""

from __future__ import annotations

from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class Routine(Base):
    __tablename__ = "rutinas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String(150), nullable=False)
    categoria: Mapped[str] = mapped_column(String(80), nullable=False)
    color: Mapped[str] = mapped_column(String(20), nullable=False)
    icono: Mapped[str] = mapped_column(String(50), nullable=False)
    hora: Mapped[str] = mapped_column(String(8), nullable=False, default="08:00")
    hecho: Mapped[bool] = mapped_column(Boolean, default=False)