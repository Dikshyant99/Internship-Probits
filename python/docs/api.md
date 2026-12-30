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
| 6 | List candidates | `GET` | `/candidates` | none | `200` | none |
| 7 | Fetch one candidate | `GET` | `/candidates/{candidate_id}` | none | `200` | `404`, `422` |
| 8 | Register a candidate | `POST` | `/candidates` | `name`, `email`, `profile` | `201` | `409`, `422` |
| 9 | Update a candidate | `PATCH` | `/candidates/{candidate_id}` | any of `name`, `email`, `profile` | `200` | `404`, `409`, `422` |
| 10 | Delete a candidate | `DELETE` | `/candidates/{candidate_id}` | none | `204` | `404`, `409`, `422` |
| 11 | Apply for a job | `POST` | `/applications` | `job_id`, `candidate_id` | `201` | `404`, `409`, `422` |
| 12 | Fetch one application | `GET` | `/applications/{application_id}` | none | `200` | `404`, `422` |
| 13 | Move to a new stage | `PATCH` | `/applications/{application_id}` | `stage` | `200` | `404`, `409`, `422` |
| 14 | List a job's applications | `GET` | `/jobs/{job_id}/applications` | none | `200` | `404`, `422` |
| 15 | Best-matching candidates | `GET` | `/jobs/{job_id}/matches` | none | `200` | `404`, `409`, `422` |

**Query parameters**

- `GET /jobs` accepts an optional `?status=open` or `?status=closed` filter.
- `GET /jobs/{job_id}/matches` accepts an optional `?limit=`, from 1 to 50. The default is 5.
  It returns candidates from most to least similar, each with a `score`. A higher score means
  the profile is closer in meaning to the job. It does not mean the person is suitable.

---

## Status codes

| Code  | Meaning                                         |
|-------|-------------------------------------------------|
| `200` | OK: request succeeded                           |
| `201` | Created: new resource was created               |
| `204` | No Content: deleted successfully, empty body    |
| `404` | Not Found: no job, candidate or application with that id |
| `409` | Conflict: the request breaks a rule, such as applying twice or using a taken email |
| `422` | Unprocessable Entity: invalid input or parameters |
