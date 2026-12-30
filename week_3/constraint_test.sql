-- Week 3, Tuesday: break every constraint, then compare EXPLAIN.
-- Run after schema.sql and queries.sql.

-- ============ 1. Every statement here SHOULD FAIL ============
-- Copy each error message into your notes.

-- jobs: primary key (OVERRIDING lets us force an id that is already used)
INSERT INTO jobs (id, title, description, location) OVERRIDING SYSTEM VALUE
VALUES (1, 'Copy', 'Same id as job 1', 'Kathmandu');

-- jobs: NOT NULL on title
INSERT INTO jobs (description, location) VALUES ('No title', 'Kathmandu');

-- jobs: ck_jobs_title_length
INSERT INTO jobs (title, description, location) VALUES (repeat('x', 101), 'Title too long', 'Kathmandu');

-- jobs: ck_jobs_description_not_empty
INSERT INTO jobs (title, description, location) VALUES ('Tester', '', 'Kathmandu');

-- jobs: ck_jobs_location_not_empty
INSERT INTO jobs (title, description, location) VALUES ('Tester', 'Tests things', '');

-- jobs: ck_jobs_status
UPDATE jobs SET status = 'paused' WHERE id = 1;

-- candidates: ck_candidates_name_not_empty
INSERT INTO candidates (name, email, profile) VALUES ('', 'new@example.com', 'Some profile');

-- candidates: NOT NULL on email
INSERT INTO candidates (name, profile) VALUES ('Dipa KC', 'Some profile');

-- candidates: uq_candidates_email
INSERT INTO candidates (name, email, profile) VALUES ('Another Asha', 'asha@example.com', 'Some profile');

-- candidates: ck_candidates_profile_not_empty
INSERT INTO candidates (name, email, profile) VALUES ('Dipa KC', 'dipa@example.com', '');

-- applications: fk_applications_job (job 999 does not exist)
INSERT INTO applications (job_id, candidate_id) VALUES (999, 1);

-- applications: fk_applications_candidate (candidate 999 does not exist)
INSERT INTO applications (job_id, candidate_id) VALUES (1, 999);

-- applications: ck_applications_stage
UPDATE applications SET stage = 'maybe' WHERE id = 1;

-- applications: uq_applications_candidate_job (candidate 1 already applied to job 1)
INSERT INTO applications (job_id, candidate_id) VALUES (1, 1);

-- ON DELETE RESTRICT: job 1 and candidate 1 still have applications
DELETE FROM jobs WHERE id = 1;
DELETE FROM candidates WHERE id = 1;

-- ============ 2. EXPLAIN before and after the index ============
-- Everything is inside a transaction that ends in ROLLBACK,
-- so the test rows disappear afterwards.

BEGIN;

DROP INDEX IF EXISTS ix_applications_job_id;

INSERT INTO jobs (title, description, location)
SELECT 'Job ' || n, 'Test job', 'Kathmandu' FROM generate_series(1, 200) AS n;

INSERT INTO candidates (name, email, profile)
SELECT 'Person ' || n, 'person' || n || '@example.com', 'Test profile'
FROM generate_series(1, 500) AS n;

-- 200 test jobs x 500 test candidates = 100,000 applications.
INSERT INTO applications (job_id, candidate_id)
SELECT jobs.id, candidates.id
FROM jobs CROSS JOIN candidates
WHERE jobs.title LIKE 'Job %' AND candidates.name LIKE 'Person %';

-- 500 applications for job 3.
INSERT INTO applications (job_id, candidate_id)
SELECT 3, id FROM candidates WHERE name LIKE 'Person %';

ANALYZE applications;

-- Before
EXPLAIN SELECT * FROM applications WHERE job_id = 3;

CREATE INDEX ix_applications_job_id ON applications (job_id);

-- After
EXPLAIN SELECT * FROM applications WHERE job_id = 3;

ROLLBACK;