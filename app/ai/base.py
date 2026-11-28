"""Base AI abstraction contract."""

from __future__ import annotations

from abc import ABC, abstractmethod


class AIProvider(ABC):
    """Provider interface for online free AI services."""

    @abstractmethod
    def generate_motivation(self, context: str) -> str:
        """Return a motivational phrase for the user."""


class AIService:
    """Switchable AI service wrapper."""

    def __init__(self, provider: AIProvider):
        self.provider = provider

    def get_motivation(self, context: str) -> str:
        return self.provider.generate_motivation(context)
