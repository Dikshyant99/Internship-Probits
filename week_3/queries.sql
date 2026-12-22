Create table jobs(
                id INTEGER GENERATED ALWAYS AS PRIMARY KEY,
                title TEXT NOT NULL,
                location TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT "OPEN",
                created_at TIMESTAMPZ NOT NULL DEFAULT NOW());

Create table jobs(
            id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            title TEXT NOT NULL,
            location TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT "OPEN",
            created_at TIMESTAMPZ NOT NULL DEFAULT NOW());
Create table jobs(
            id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            title TEXT NOT NULL,
            location TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT "OPEN",
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
Create table jobs(
            id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
            title TEXT NOT NULL,
            location TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'OPEN',
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW());
\d jobs
INSERT INTO jobs Values(1,"backend Engineer","Kathmandu","open","2026-12-01")

SELECT id, title FROM jobs WHERE location = 'Kathmandu';

INSERT INTO jobs Values(1,"backend Engineer","Kathmandu","open","2026-12-01");

INSERT INTO jobs Values(1,'backend Engineer','Kathmandu','open','2026-12-01');

INSERT INTO jobs Values('backend Engineer','Kathmandu','open','2026-12-01');

INSERT INTO jobs(title , location,status,created_at) Values('backend Engineer','Kathmandu','open','2026-12-01');
Select * from jobs where location = 'Kathmandu';

INSERT INTO jobs (title, location, status, created_at) VALUES('Data Analyst',      'Pokhara',   'open',   '2026-12-05'),
    ('QA Engineer',       'Kathmandu', 'closed', '2026-12-08'),
    ('Frontend Engineer', 'Lalitpur',  'open',   '2026-12-15'),
    ('DevOps Engineer',   'Kathmandu', 'open',   '2026-12-20');
select * from jobs;
\dt
\djobs
\d jobs

select * from jobs;
\dt
\djobs
\d jobs
Select id, title from jobs where status = 'open';
select id , title from jobs ORDER BY created_at DESC LIMIT;
select id , title from jobs ORDER BY created_at DESC LIMIT 1;
select location , COUNT(*) from jobs GROUP BY location;

CREATE TABLE candidates (
    id    INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name  TEXT NOT NULL,
    email TEXT NOT NULL
);

CREATE TABLE applications (
    id           INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    job_id       INTEGER NOT NULL REFERENCES jobs (id),
    candidate_id INTEGER NOT NULL REFERENCES candidates (id),
    stage        TEXT NOT NULL DEFAULT 'applied'
);

INSERT INTO candidates (name, email) VALUES
    ('Asha Rai',    'asha@example.com'),
    ('Bikash Lama', 'bikash@example.com'),
    ('Chandra Oli', 'chandra@example.com');

INSERT INTO applications (job_id, candidate_id, stage) VALUES
    (1, 1, 'applied'),
    (1, 2, 'interview'),
    (2, 3, 'applied'),
    (4, 1, 'applied');

select application.id, jobs.title,application.stage
FROM application
JOIN jobs on jobs.id = applications.job_is;
select applications.id, jobs.title,applications.stage
FROM applications
JOIN jobs on jobs.id = applications.job_is;
select applications.id, jobs.title,applications.stage
FROM applications
JOIN jobs ON jobs.id = applications.job_id
JOIN candidates ON candidates.id = applications.candidate_id;
select id, title,status from jobs where id=2;
select  title,status from jobs where id=2;
select id, title,status from jobs where id=2;
update jobs set status = 'closed';
select id, title,status from jobs where id=2;
select * from applications
select * from applications;
Select * from applications;
Delete FROM applications where id = 4;
DELETE FROM jobs WHERE id = 1;
\s
(DAY ONE END)
