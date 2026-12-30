from fastapi.testclient import TestClient
from sqlalchemy import Engine, event


def add_applications(*, client: TestClient, job_id: int, first: int, last: int) -> None:
    """Helper: create candidates number first to last, and let each one apply."""
    for number in range(first, last + 1):
        body = {
            "name": f"Person {number}",
            "email": f"person{number}@example.com",
            "profile": "Python",
        }
        candidate = client.post("/candidates", json=body).json()
        application = {"job_id": job_id, "candidate_id": candidate["id"]}
        assert client.post("/applications", json=application).status_code == 201


def count_queries(*, client: TestClient, engine: Engine, url: str) -> int:
    """Helper: call the url and count the SELECT queries it sends."""
    selects: list[str] = []

    def remember(conn, cursor, statement, *args) -> None:  # type: ignore[no-untyped-def]
        if statement.startswith("SELECT"):
            selects.append(statement)

    event.listen(engine, "before_cursor_execute", remember)
    try:
        assert client.get(url).status_code == 200
    finally:
        event.remove(engine, "before_cursor_execute", remember)
    return len(selects)


def test_listing_applications_sends_a_fixed_number_of_queries(
    client: TestClient, engine: Engine
) -> None:
    body = {"title": "Developer", "description": "Python", "location": "Kathmandu"}
    job_id = client.post("/jobs", json=body).json()["id"]
    url = f"/jobs/{job_id}/applications"

    add_applications(client=client, job_id=job_id, first=1, last=1)
    with_one = count_queries(client=client, engine=engine, url=url)

    add_applications(client=client, job_id=job_id, first=2, last=20)
    with_twenty = count_queries(client=client, engine=engine, url=url)

    assert with_twenty == with_one
