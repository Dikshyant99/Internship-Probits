DROP TABLE IF EXISTS applications, candidates, jobs;

CREATE TABLE jobs (
    -- Rule: every job has one unique id, chosen by the database.
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Rule: a title is required and has 1 to 100 characters.
    title TEXT NOT NULL
        CONSTRAINT ck_jobs_title_length CHECK (char_length(title) BETWEEN 1 AND 100),

    -- Rule: a description is required and cannot be empty.
    description TEXT NOT NULL
        CONSTRAINT ck_jobs_description_not_empty CHECK (description <> ''),

    -- Rule: a location is required and cannot be empty.
    location TEXT NOT NULL
        CONSTRAINT ck_jobs_location_not_empty CHECK (location <> ''),

    -- Rule: a job is open or closed, and starts open.
    status TEXT NOT NULL DEFAULT 'open'
        CONSTRAINT ck_jobs_status CHECK (status IN ('open', 'closed')),

    -- Rule: we always know when a job was created.
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE candidates (
    -- Rule: every candidate has one unique id, chosen by the database.
    id INTEGER  GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Rule: a name is required and cannot be empty.
    name TEXT NOT NULL
        CONSTRAINT ck_candidates_name_not_empty CHECK ( name <> ''),

    -- Rule: an email is required, and two candidates cannot share one.
    email TEXT NOT NULL
        CONSTRAINT uq_candidates_email UNIQUE,

    -- Rule: a profile is required and cannot be empty.
    profile TEXT NOT NULL
        CONSTRAINT ck_candidates_profile_not_empty CHECK (profile <> ''),

    -- Rule: we always know when a candidate was registered.
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE applications (
    -- Rule: every application has one unique id, chosen by the database.
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    -- Rule: an application points to a job that exists.
    job_id INTEGER NOT NULL
        CONSTRAINT fk_applications_job REFERENCES jobs (id) ON DELETE RESTRICT,

    -- Rule: an application points to a candidate that exists.
    candidate_id INTEGER NOT NULL
        CONSTRAINT fk_applications_candidate REFERENCES candidates (id) ON DELETE RESTRICT,

    -- Rule: a stage is one of the allowed values, and starts at applied.
    stage TEXT NOT NULL DEFAULT 'applied'
              CONSTRAINT ck_applications_stage CHECK (stage IN ('applied', 'screening', 'interview', 'offer', 'hired', 'rejected')),

    -- Rule: we always know when an application was submitted.
    created_at TIMESTAMPTZ NOT NULL DEFAULT now (),

    -- Rule: a candidate cannot apply to the same job twice.
    CONSTRAINT uq_applications_candidate_job UNIQUE (candidate_id, job_id));

-- Speeds up finding all applications for one job.
CREATE INDEX ix_applications_job_id ON applications (job_id);
