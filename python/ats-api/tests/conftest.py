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
from ats_api.models import CandidateRow, UserRow
from ats_api.security import create_token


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
def anonymous(session: Session) -> Iterator[TestClient]:
    """A fake browser that is not logged in. It uses the test's session."""
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


def log_in_as(*, session: Session, user: UserRow) -> TestClient:
    """Save a user and return a browser that sends their token every time."""
    session.add(user)
    session.commit()
    token = create_token(user_id=user.id)
    return TestClient(app, headers={"Authorization": f"Bearer {token}"})


@pytest.fixture
def client(session: Session, anonymous: TestClient) -> TestClient:
    """A fake browser that is logged in as a recruiter."""
    # Tests log in with a token, so this account needs no real password.
    recruiter = UserRow(
        email="recruiter@example.com", password_hash="none", role="recruiter"
    )
    return log_in_as(session=session, user=recruiter)


@pytest.fixture
def candidate_client(session: Session, anonymous: TestClient) -> TestClient:
    """A fake browser that is logged in as a candidate with their own profile."""
    profile = CandidateRow(name="Maya", email="maya@example.com", profile="Python")
    maya = UserRow(
        email="maya@example.com",
        password_hash="none",
        role="candidate",
        candidate=profile,
    )
    return log_in_as(session=session, user=maya)
