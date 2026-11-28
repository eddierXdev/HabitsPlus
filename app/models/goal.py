"""Goal model."""

from __future__ import annotations

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class Goal(Base):
    __tablename__ = "objetivos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String(150), nullable=False)
    descripcion: Mapped[str] = mapped_column(String(500), nullable=False)
    progreso: Mapped[int] = mapped_column(Integer, default=0)
    plazo: Mapped[str] = mapped_column(String(50), default="")
    recompensa: Mapped[str] = mapped_column(String(50), default="")