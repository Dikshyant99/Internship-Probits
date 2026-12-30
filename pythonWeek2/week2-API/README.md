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

The migrations so far, in order:

| Migration | What it does |
|---|---|
| `66c7b7907817` create ats tables | Creates `jobs`, `candidates` and `applications`, with their constraints and the `job_id` index |
| `484d80c98605` add salary_range to jobs | Adds an optional `salary_range` column to `jobs` |
| `bc0b828dd02f` add embeddings | Turns on the pgvector extension and adds an `embedding` column to `jobs` and `candidates` |

`salary_range` is only in the database for now. The API does not return it, so
clients see the same API as before.

To check that the models and the database match, run `uv run alembic check`.

### Changing the tables

Never change the tables by hand. Use a migration:

1. Change `src/week2_api/models.py`.
2. Run `uv run alembic revision --autogenerate -m "what changed"`.
3. Read the new file in `migrations/versions`.
4. Run `uv run alembic upgrade head`.

`uv run alembic downgrade -1` undoes the last migration. It also deletes the data
in any table or column that the migration added.

## 5. Start the API

```powershell
uv run uvicorn week2_api.main:app --reload
```

Open <http://127.0.0.1:8000/docs> to try the endpoints.

The first time you create a job or candidate, the embedding model is downloaded, so
that request is slow. After that, set `$env:HF_HUB_OFFLINE = "1"` before starting
the API to skip the online checks.

To try the matching with example data, run:

```powershell
uv run python scripts/add_examples.py
```

If there are rows from before the embeddings were added, fill them in with
`uv run python scripts/fill_embeddings.py`.

## 6. Run the tests

```powershell
uv run pytest
```

The tests build the tables in `ats_test` with the same migrations. Each test
runs in a transaction that is rolled back at the end, so tests do not affect
each other or the data in `ats`. The tests use a fake `embed` function, so they
never load the model.

To check the code itself:

```powershell
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests scripts
```

## How the code is organised

| File | What it does |
|---|---|
| `src/week2_api/main.py` | Endpoints and HTTP errors. The only file that uses FastAPI. |
| `src/week2_api/services/` | Business rules. Each function receives a database session. |
| `src/week2_api/schemas.py` | Pydantic models: the JSON the API receives and returns |
| `src/week2_api/models.py` | SQLAlchemy models: the database tables |
| `src/week2_api/embedding.py` | Turns a text into 384 numbers that capture its meaning |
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

## Indexes

PostgreSQL creates an index for every primary key and `UNIQUE` constraint, but not
for foreign keys. Listing the applications for one job searches by `job_id`, so
that column has its own index, `ix_applications_job_id`. The index behind
`uq_applications_candidate_job` does not help much there, because it is sorted by
`candidate_id` first.

## Why the data survives a restart

PostgreSQL saves every committed change to disk, so the rows are still there
after `docker restart ats-db` or after the API restarts. In week 2 the data was
in Python's memory, which is cleared every time the server stops.

## How the matching works

When a job or candidate is created, or its text changes, the app stores an
embedding: 384 numbers from the `all-MiniLM-L6-v2` model. A job uses its title and
description. A candidate uses only the profile, because a name says nothing about
skills and could bring in bias.

`GET /jobs/{job_id}/matches` only compares stored embeddings, using cosine distance
in PostgreSQL. It never runs the model during a search.

## Matching: three results that looked wrong

The job was "Backend Engineer: build and maintain APIs with Python, FastAPI and
PostgreSQL". Scores come from `GET /jobs/{job_id}/matches`.

1. **Chandra came 2nd (0.74) with "I have no experience with Python, FastAPI or
   PostgreSQL".** The profile names the same tools as the job. The model notices
   the shared topic, but mostly misses that "no" reverses the meaning.
2. **Eshan came 3rd (0.65), but is a recruiter.** The profile mentions backend
   engineers, Python and FastAPI. The model measures what a text is about, not
   whether the person has those skills.
3. **Hari came 7th (0.06), but is a backend developer who uses Python and
   FastAPI.** The profile is in Nepali, and the model was trained mainly on
   English, so it could not see the match.

A score shows how similar two texts are, not whether a person is suitable. A
person must always check the ranking.

## The N+1 problem

`GET /jobs/{job_id}/applications` always sends 2 queries, however many
applications there are. It returns only ids, so it never loads the candidates.
A test checks this.

`scripts/n_plus_one.py` shows what would happen if we also listed each
candidate's name, with 50 applications:

| | Queries |
|---|---|
| Before: load each candidate when it is needed | 51 |
| After: load them together with `selectinload` | 2 |
