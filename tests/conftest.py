"""Pytest configuration: isolate tests from the app's real database."""

import os

# Force the test database instead of inheriting LIFEOS_DB_URL from the shell.
# Using setdefault() here would let an exported LIFEOS_DB_URL point the test
# suite at the real lifeos.db and wipe the user's data.
os.environ["LIFEOS_DB_URL"] = "sqlite:///./test_lifeos.db"
os.environ["LIFEOS_DEBUG"] = "0"

import pytest  # noqa: E402

from app.database.database import Base, engine  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def prepare_database() -> None:
    """Recreate the test schema once per test session."""
    assert "test_lifeos.db" in str(engine.url), (
        "Refusing to run tests against a non-test database: " f"{engine.url}"
    )
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def clean_database(prepare_database: None) -> None:
    """Delete every row before each test so tests stay order-independent."""
    with engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())
    yield
