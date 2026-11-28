"""Application configuration and settings."""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path


def _default_database_url() -> str:
    """Keep the SQLite file next to the app, independent of the cwd.

    When frozen (PyInstaller) the database lives beside the executable; when
    running from source it lives at the repository root.
    """
    if getattr(sys, "frozen", False):
        base = Path(sys.executable).resolve().parent
    else:
        base = Path(__file__).resolve().parent.parent
    return f"sqlite:///{(base / 'lifeos.db').as_posix()}"


@dataclass(frozen=True)
class Settings:
    app_name: str = os.environ.get("LIFEOS_APP_NAME", "LifeOS")
    database_url: str = os.environ.get("LIFEOS_DB_URL", _default_database_url())
    debug: bool = os.environ.get("LIFEOS_DEBUG", "0") == "1"


settings = Settings()
