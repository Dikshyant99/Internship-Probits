"""Create a recruiter account. Sign-up only creates candidates."""

from getpass import getpass

from sqlalchemy.exc import IntegrityError

from ats_api.db import SessionLocal
from ats_api.models import UserRow
from ats_api.schemas import Role
from ats_api.security import hash_password

email = input("Email: ").strip().lower()
# getpass hides what you type, so the password does not stay on the screen.
password = getpass("Password (at least 8 characters): ")
if len(password) < 8:
    raise SystemExit("That password is too short")

with SessionLocal() as session:
    session.add(
        UserRow(
            email=email,
            password_hash=hash_password(password),
            role=Role.RECRUITER.value,
        )
    )
    try:
        session.commit()
    except IntegrityError:
        raise SystemExit(f"{email} already has an account") from None

print(f"Created the recruiter {email}")
