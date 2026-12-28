# ATS API

An applicant tracking system (ATS): an API for jobs, candidates and
applications. It is built with FastAPI, SQLAlchemy and PostgreSQL.

Run every command below from this folder (`week2-API`), in PowerShell.

## What you need

- [Docker Desktop](https://www.docker.com/products/docker-desktop/), open and running
- [uv](https://docs.astral.sh/uv/)

## 1. Install the packages

```powershell
uv sync
```

## 2. Start the database

The first time, create the container:

```powershell
docker run --name ats-db -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=ats -p 5433:5432 -d pgvector/pgvector:pg17
```

It uses port 5433 on your computer, so it does not clash with a PostgreSQL that
is already installed and using the usual port, 5432.

After that, start the same container again:

```powershell
docker start ats-db
```

The tests use their own database, so create it once:

```powershell
docker exec ats-db createdb -U postgres ats_test
```

## 3. Set the environment variables

Copy the example file, then change the values if yours are different:

```powershell
Copy-Item .env.example .env
```

| Variable | What it is for |
|---|---|
| `DATABASE_URL` | The database the API uses |
| `TEST_DATABASE_URL` | The database the tests use |

Git must never track `.env`.

## 4. Run the migrations

This creates the tables, or updates them to the newest version:

```powershell
uv run alembic upgrade head
```

To undo the last migration, run `uv run alembic downgrade -1`.

## 5. Start the API

```powershell
uv run uvicorn week2_api.main:app --reload
```

Open <http://127.0.0.1:8000/docs> to try the endpoints.

## 6. Run the tests

```powershell
uv run pytest
```

The tests build the tables in `ats_test` with the same migrations. Each test
runs in a transaction that is rolled back at the end, so tests do not affect
each other or the data in `ats`.

## How the code is organised

| File | What it does |
|---|---|
| `src/week2_api/main.py` | Endpoints and HTTP errors. The only file that uses FastAPI. |
| `src/week2_api/services/` | Business rules. Each function receives a database session. |
| `src/week2_api/schemas.py` | Pydantic models: the JSON the API receives and returns |
| `src/week2_api/models.py` | SQLAlchemy models: the database tables |
| `src/week2_api/db.py` | The database connection, and one session per request |
| `src/week2_api/config.py` | Reads the environment variables |
| `migrations/` | Alembic migrations: every change to the tables, in order |

## Rules the database enforces

| Rule | Constraint | API error |
|---|---|---|
| A candidate cannot apply to the same job twice | `uq_applications_candidate_job` | 409 `already_applied` |
| Two candidates cannot share an email | `uq_candidates_email` | 409 `email_taken` |
| A job with applications cannot be deleted | `fk_applications_job` | 409 `job_has_applications` |
| A candidate with applications cannot be deleted | `fk_applications_candidate` | 409 `candidate_has_applications` |
| A stage is one of the allowed values | `ck_applications_stage` | 422, because Pydantic checks it first |

Two rules stay in Python. An application cannot skip a stage, because a CHECK
constraint sees only the new value and not the old one. A candidate cannot apply
to a closed job, because that rule needs a value from another table.

## Why the data survives a restart

PostgreSQL saves every committed change to disk, so the rows are still there
after `docker restart ats-db` or after the API restarts. In week 2 the data was
in Python's memory, which is cleared every time the server stops.
