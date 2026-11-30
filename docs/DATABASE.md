# Database Documentation

PostgreSQL 16, accessed through SQLAlchemy 2.0 (sync) with Alembic migrations.

## 1. Connection

DSN comes from `DATABASE_URL` (see `.env.example`):

```
postgresql+psycopg://assess:assess@localhost:5432/assessment
```

Local database is provided by `docker compose up -d postgres`.

## 2. Table specifications

### 2.1 Identity & roles

**roles**
| column | type | constraints |
|---|---|---|
| id | SMALLSERIAL | PK |
| name | TEXT | UNIQUE NOT NULL (`teacher`,`student`,`admin`) |

**users**
| column | type | constraints |
|---|---|---|
| id | BIGSERIAL | PK |
| email | TEXT(320) | UNIQUE NOT NULL (stored lower-cased by the app) |
| password_hash | TEXT | NOT NULL |
| full_name | TEXT | NOT NULL |
| role_id | SMALLINT | FK `roles.id` NOT NULL |
| is_active | BOOLEAN | NOT NULL DEFAULT true |
| created_at / updated_at | TIMESTAMPTZ | NOT NULL DEFAULT now() |

Indexes: `ux_users_email (email)`, `ix_users_role_id (role_id)`.

**teacher_profiles**: `id PK`, `user_id FK UNIQUE`, `department TEXT`, `designation TEXT`.

**student_profiles**: `id PK`, `user_id FK UNIQUE`, `roll_number TEXT UNIQUE`, `batch TEXT`, `program TEXT`.

### 2.2 Assignment & questions

**assignments**
| column | type | constraints |
|---|---|---|
| id | BIGSERIAL | PK |
| teacher_id | BIGINT | FK `teacher_profiles.id` |
| title | TEXT | NOT NULL |
| description | TEXT | |
| total_marks | NUMERIC(6,2) | NOT NULL CHECK > 0 |
| duration_minutes | INT | NOT NULL CHECK > 0 |
| deadline | TIMESTAMPTZ | |
| status | TEXT | CHECK in (`draft`,`published`,`closed`) DEFAULT `draft` |
| allow_retake | BOOLEAN | DEFAULT false |
| randomize_questions | BOOLEAN | DEFAULT false |
| created_at / updated_at | TIMESTAMPTZ | |

Indexes: `ix_assignments_teacher_id`, `ix_assignments_status`.

**questions**
| column | type | constraints |
|---|---|---|
| id | BIGSERIAL | PK |
| type | TEXT | CHECK in (`mcq`,`descriptive`,`programming`) |
| body | TEXT | NOT NULL |
| language | TEXT | nullable (programming only) |
| expected_answer | TEXT | nullable (descriptive rubric base) |
| rubric | JSONB | nullable (concept → max marks) |
| difficulty | TEXT | CHECK in (`easy`,`medium`,`hard`) |
| variant_group_id | BIGINT | FK `questions.id` NULL (variants share this) |
| created_by | BIGINT | FK `users.id` |
| created_at / updated_at | TIMESTAMPTZ | |

**question_options**: `id PK`, `question_id FK`, `body TEXT`, `is_correct BOOLEAN`, `order_index INT`.

**question_test_cases**: `id PK`, `question_id FK`, `input TEXT`, `expected_output TEXT`, `is_hidden BOOLEAN DEFAULT false`, `weight NUMERIC(4,2) DEFAULT 1`.

**assignment_questions**: `id PK`, `assignment_id FK`, `question_id FK`, `order_index INT`, `marks NUMERIC(6,2)`; UNIQUE(`assignment_id`,`order_index`).

### 2.3 Attempts & answers

**student_attempts**
| column | type | constraints |
|---|---|---|
| id | BIGSERIAL | PK |
| assignment_id | BIGINT | FK |
| student_id | BIGINT | FK `student_profiles.id` |
| status | TEXT | CHECK in (`in_progress`,`submitted`,`evaluated`,`expired`) |
| started_at | TIMESTAMPTZ | NOT NULL DEFAULT now() |
| expires_at | TIMESTAMPTZ | computed server-side |
| seed | BIGINT | randomization seed |
| last_heartbeat_at | TIMESTAMPTZ | for timing analysis |
UNIQUE(`assignment_id`,`student_id`) unless `allow_retake`.

**student_answers**: `id PK`, `attempt_id FK`, `assignment_question_id FK`, `answer_payload JSONB`, `saved_at TIMESTAMPTZ`; UNIQUE(`attempt_id`,`assignment_question_id`).

**submissions**: `id PK`, `attempt_id FK UNIQUE`, `submitted_at TIMESTAMPTZ`, `total_score NUMERIC(6,2)`, `status TEXT`.

### 2.4 Evaluation, skills, AI

**evaluation_results**: `id PK`, `submission_id FK`, `student_answer_id FK NULL`, `method TEXT CHECK in (deterministic, ai, teacher_override)`, `score NUMERIC(6,2)`, `max_score NUMERIC(6,2)`, `confidence NUMERIC(4,3) NULL`, `feedback TEXT`, `details JSONB`, `requires_review BOOLEAN DEFAULT false`, `created_at`.

**skill_profiles**: `id PK`, `student_id FK`, `topic TEXT`, `mastery NUMERIC(5,4)`, `attempts_count INT`, `updated_at`; UNIQUE(`student_id`,`topic`).

**ai_agent_runs**: `id PK`, `agent TEXT`, `attempt_id FK NULL`, `submission_id FK NULL`, `input_hash TEXT`, `model TEXT`, `prompt_tokens INT`, `completion_tokens INT`, `latency_ms INT`, `status TEXT`, `error TEXT NULL`, `created_at`.

### 2.5 Integrity

**integrity_events**: `id PK`, `attempt_id FK`, `type TEXT CHECK in (visibility_hidden, window_blur, fullscreen_exit, paste, copy, devtools, timing_anomaly)`, `payload JSONB`, `occurred_at TIMESTAMPTZ`, `received_at TIMESTAMPTZ DEFAULT now()`. Index `ix_integrity_events_attempt_id`.

**similarity_results**: `id PK`, `submission_id FK`, `compared_submission_id BIGINT NULL`, `kind TEXT CHECK in (code, text)`, `score NUMERIC(5,4)`, `evidence JSONB`, `created_at`.

**integrity_reviews**: `id PK`, `attempt_id FK`, `reviewed_by FK users.id NULL`, `decision TEXT CHECK in (pending, cleared, flagged, escalated)`, `notes TEXT`, `appeal_status TEXT CHECK in (none, requested, upheld, rejected)`, `created_at / updated_at`.

### 2.6 Reporting & audit

**reports**: `id PK`, `scope TEXT CHECK in (student, assignment, class)`, `assignment_id FK NULL`, `student_id FK NULL`, `generated_by FK users.id`, `format TEXT`, `content JSONB`, `file_path TEXT NULL`, `created_at`.

**audit_logs**: `id PK`, `actor_user_id FK users.id NULL`, `action TEXT`, `entity TEXT`, `entity_id TEXT`, `metadata JSONB`, `ip TEXT`, `created_at`.

## 3. Indexing strategy

- Every FK column is indexed.
- Composite: `(assignment_id, student_id)` on attempts; `(attempt_id, assignment_question_id)` on answers.
- Partial index on `assignments(status) WHERE status='published'`.
- GIN on JSONB columns used for filtering (`integrity_events.payload`, `evaluation_results.details`).

## 4. Migrations

- Alembic lives in `backend/alembic/`; config in `backend/alembic.ini`.
- `database/schema.sql` mirrors the target schema for review/onboarding and for
  a plain `psql -f database/schema.sql` bootstrap.
- Workflow: `alembic revision --autogenerate -m "..."` → review diff → `alembic upgrade head`.
- **Never** edit an applied migration; create a new one.
- The test suite runs against an in-memory SQLite database (see
  `backend/tests/conftest.py`) so it needs no Docker; production and the
  migrations target PostgreSQL.

## 5. Data integrity rules

- Deleting an assignment is a *soft* cascade decision: attempts/submissions are
  retained for audit; only drafts are hard-deleted.
- Marks are validated `0 <= score <= max_score` at the service layer and by CHECK.
- `assignment.total_marks` must equal `SUM(assignment_questions.marks)` before publish.
