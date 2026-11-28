"""User model."""

from __future__ import annotations

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class User(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    nivel: Mapped[int] = mapped_column(Integer, default=1)
    experiencia: Mapped[int] = mapped_column(Integer, default=0)
    monedas: Mapped[int] = mapped_column(Integer, default=0)
    racha: Mapped[int] = mapped_column(Integer, default=0)
