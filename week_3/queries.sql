-- Week 3, Monday: SQL by hand.
-- Run on EMPTY tables created by schema.sql (the ids below assume they start at 1).

-- ============ 1. INSERT ============

INSERT INTO jobs (title, description, location, status, created_at) VALUES
    ('Backend Engineer',  'Build APIs with Python and FastAPI',    'Kathmandu', 'open',   '2026-12-01'),
    ('Data Analyst',      'Analyse hiring data with SQL',          'Pokhara',   'open',   '2026-12-05'),
    ('QA Engineer',       'Write and run automated tests',         'Kathmandu', 'closed', '2026-12-08'),
    ('Frontend Engineer', 'Build web pages with React',            'Lalitpur',  'open',   '2026-12-15'),
    ('DevOps Engineer',   'Look after servers and deployments',    'Kathmandu', 'open',   '2026-12-20');

INSERT INTO candidates (name, email, profile) VALUES
    ('Asha Rai',    'asha@example.com',    'Python developer, 3 years of Django'),
    ('Bikash Lama', 'bikash@example.com',  'Backend developer, FastAPI and PostgreSQL'),
    ('Chandra Oli', 'chandra@example.com', 'Analyst who works with SQL and Excel');

INSERT INTO applications (job_id, candidate_id, stage) VALUES
    (1, 1, 'applied'),
    (1, 2, 'interview'),
    (2, 3, 'applied'),
    (4, 1, 'applied');

-- ============ 2. SELECT, WHERE, ORDER BY, LIMIT ============

-- Every job.
SELECT * FROM jobs;

-- Which jobs are open?
SELECT id, title FROM jobs WHERE status = 'open';

-- Which job is the newest?
SELECT id, title, created_at FROM jobs ORDER BY created_at DESC LIMIT 1;

-- Which jobs are in Kathmandu?
SELECT id, title FROM jobs WHERE location = 'Kathmandu';

-- ============ 3. COUNT and GROUP BY ============

-- How many jobs are there in each location?
SELECT location, COUNT(*) AS job_count
FROM jobs
GROUP BY location
ORDER BY job_count DESC, location;

-- ============ 4. JOIN ============

-- Each application with its job title and candidate name.
SELECT applications.id, jobs.title, candidates.name, applications.stage
FROM applications
JOIN jobs ON jobs.id = applications.job_id
JOIN candidates ON candidates.id = applications.candidate_id
ORDER BY applications.id;

-- How many applications does each job have?
-- LEFT JOIN keeps jobs with no applications, which show 0.
SELECT jobs.id, jobs.title, COUNT(applications.id) AS application_count
FROM jobs
LEFT JOIN applications ON applications.job_id = jobs.id
GROUP BY jobs.id, jobs.title
ORDER BY jobs.id;

-- ============ 5. UPDATE and DELETE (always with WHERE) ============

-- Close one job.
UPDATE jobs SET status = 'closed' WHERE id = 2;
SELECT id, title, status FROM jobs WHERE id = 2;

-- Move one application to the next stage.
UPDATE applications SET stage = 'screening' WHERE id = 1;
SELECT id, stage FROM applications WHERE id = 1;

-- Delete one application.
DELETE FROM applications WHERE id = 4;
SELECT * FROM applications ORDER BY id;