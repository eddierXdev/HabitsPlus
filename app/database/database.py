"""Database configuration for SQLite and SQLAlchemy."""

from __future__ import annotations

import shutil
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from sqlalchemy import create_engine, event, inspect
from sqlalchemy.engine import Inspector
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings


class Base(DeclarativeBase):
    """Base class for all ORM models."""


engine = create_engine(settings.database_url, echo=settings.debug, future=True)

if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragmas(dbapi_connection, _record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA busy_timeout=10000")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    future=True,
)


@contextmanager
def get_session() -> Session:
    """Yield a SQLAlchemy session and commit/rollback it automatically."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def _backup_sqlite_database() -> Path | None:
    """Copy the SQLite file before a destructive schema rebuild.

    Returns the backup path, or None when there is nothing to back up.
    """
    if engine.dialect.name != "sqlite":
        return None
    db_path = engine.url.database
    if not db_path or db_path == ":memory:":
        return None
    path = Path(db_path)
    if not path.exists():
        return None
    # Flush the WAL so the copied file contains every committed row.
    with engine.connect() as connection:
        connection.exec_driver_sql("PRAGMA wal_checkpoint(TRUNCATE)")
    backup = path.with_name(f"{path.name}.bak-{datetime.now():%Y%m%d-%H%M%S}")
    shutil.copy2(path, backup)
    return backup


def _schema_is_outdated(inspector: Inspector, tables: set[str]) -> bool:
    """Return True when an existing table is missing a column from the models."""
    for table in Base.metadata.sorted_tables:
        if table.name not in tables:
            continue
        existing = {column["name"] for column in inspector.get_columns(table.name)}
        expected = {column.name for column in table.columns}
        if not expected.issubset(existing):
            return True
    return False


def init_db() -> None:
    """Create database tables, rebuilding the schema when it is outdated."""
    from app import models  # noqa: F401  # register every model on Base

    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    rebuild = _schema_is_outdated(inspector, tables)

    if rebuild:
        # The old schema cannot be migrated in place, so keep a copy of the
        # user's data before dropping the tables.
        _backup_sqlite_database()
        Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)