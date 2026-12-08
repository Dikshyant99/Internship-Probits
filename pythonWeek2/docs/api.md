# API Design

An API for an **applicant tracking system (ATS)**: post jobs, register candidates, and follow each application through hiring.

 All requests and responses use **JSON**.

---

## Endpoints

| # | What it does | Method   | URL              | Request body                                      | Success | Errors        |
|---|--------------|----------|------------------|---------------------------------------------------|---------|---------------|
| 1 | List jobs    | `GET`    | `/jobs`          | none                                              | `200`   | `422`         |
| 2 | Fetch one job| `GET`    | `/jobs/{job_id}` | none                                              | `200`   | `404`, `422`  |
| 3 | Create a job | `POST`   | `/jobs`          | `title`, `description`, `location`                | `201`   | `422`         |
| 4 | Update a job | `PATCH`  | `/jobs/{job_id}` | any of `title`, `description`, `location`, `status` | `200` | `404`, `422`  |
| 5 | Delete a job | `DELETE` | `/jobs/{job_id}` | none                                              | `204`   | `404`, `409`, `422` |

**Query parameters**

- `GET /jobs` accepts an optional `?status=open` or `?status=closed` filter.

---

## Status codes

| Code  | Meaning                                         |
|-------|-------------------------------------------------|
| `200` | OK: request succeeded                           |
| `201` | Created: new resource was created               |
| `204` | No Content: deleted successfully, empty body    |
| `404` | Not Found: no job with that `job_id`            |
| `409` | Conflict: the job can't be deleted in its current state |
| `422` | Unprocessable Entity: invalid input or parameters |
