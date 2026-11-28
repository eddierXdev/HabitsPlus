"""Concrete providers for free online AI APIs."""

from __future__ import annotations

from app.ai.base import AIProvider


class GeminiFreeProvider(AIProvider):
    def generate_motivation(self, context: str) -> str:
        return f"Gemini Free: Mantén el impulso. {context}"


class OpenRouterFreeProvider(AIProvider):
    def generate_motivation(self, context: str) -> str:
        return f"OpenRouter Free: Tu constancia compensa tu esfuerzo. {context}"


class GroqFreeProvider(AIProvider):
    def generate_motivation(self, context: str) -> str:
        return f"Groq Free: Cada pequeño paso suma. {context}"


class HuggingFaceInferenceProvider(AIProvider):
    def generate_motivation(self, context: str) -> str:
        return f"Hugging Face: Hoy es una oportunidad para construir mejor hábitos. {context}"
