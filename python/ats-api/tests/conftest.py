from collections.abc import Iterator

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session

from ats_api import embedding
from ats_api.config import settings
from ats_api.db import get_session
from ats_api.main import app


def fake_embed(text: str) -> list[float]:
    """Stand in for the real model: texts with the same keywords get close vectors."""
    vector = [0.0] * embedding.DIMENSIONS
    vector[0] = 1.0  # never all zeros, because then there is no direction
    for position, keyword in enumerate(["python", "sql", "chef"], start=1):
        if keyword in text.lower():
            vector[position] = 1.0
    return vector


@pytest.fixture(autouse=True)
# autouse=True means every test uses the fake, so no test loads the slow model.
def use_fake_embed(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(embedding, "embed", fake_embed)


@pytest.fixture(scope="session")
# scope="session" means this runs once for the whole test run, not once per test.
def engine() -> Iterator[Engine]:
    """Connect to the test database and build its tables with the migrations."""
    if settings.test_database_url is None:
        pytest.exit("Set TEST_DATABASE_URL in .env before running the tests")
    # migrations/env.py reads this, so the migrations run on the test database.
    settings.database_url = settings.test_database_url
    command.upgrade(Config("alembic.ini"), "head")
    test_engine = create_engine(settings.test_database_url)
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    """Give each test a session, and undo everything it did afterwards."""
    with engine.connect() as connection:
        transaction = connection.begin()
        # Start empty, with ids from 1. The rollback below undoes this too.
        connection.execute(
            text("TRUNCATE applications, candidates, jobs RESTART IDENTITY CASCADE")
        )
        # create_savepoint: a commit() in the app does not end our transaction.
        with Session(
            connection, join_transaction_mode="create_savepoint"
        ) as test_session:
            yield test_session
        transaction.rollback()


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    """A fake browser. The app uses the test's session, not the real database."""
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()
