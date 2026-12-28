from collections.abc import Iterator

import psycopg
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from week2_api.config import settings

engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(engine)


def get_session() -> Iterator[Session]:
    """Lend one session to a request, and close it afterwards."""
    with SessionLocal() as session:
        yield session


def broken_constraint(*, exc: IntegrityError) -> str | None:
    """Return the name of the constraint that rejected the data."""
    if isinstance(exc.orig, psycopg.Error):
        return exc.orig.diag.constraint_name
    return None
