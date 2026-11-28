"""Service for RPG progression and XP rules."""

from __future__ import annotations


class ExperienceService:
    """Manage user progression and level calculation."""

    @staticmethod
    def calculate_level(xp: int) -> int:
        return 1 + (xp // 100)

    @staticmethod
    def xp_for_habit(name: str) -> int:
        mapping = {
            "leer": 20,
            "ejercicio": 30,
            "programar": 40,
            "dormir 8 horas": 25,
        }
        return mapping.get(name.lower(), 10)
