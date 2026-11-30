# Database ER Diagram

PostgreSQL 16. This diagram is the canonical data model; the executable schema
lives in `database/schema.sql` and Alembic migrations live in `backend/alembic/`.

## Entity-relationship diagram

```mermaid
erDiagram
    ROLES ||--o{ USERS : "assigned"
    USERS ||--o| TEACHER_PROFILES : "has"
    USERS ||--o| STUDENT_PROFILES : "has"
    USERS ||--o{ AUDIT_LOGS : "performs"

    TEACHER_PROFILES ||--o{ ASSIGNMENTS : "authors"
    ASSIGNMENTS ||--o{ ASSIGNMENT_QUESTIONS : "contains"
    QUESTIONS ||--o{ ASSIGNMENT_QUESTIONS : "reused in"
    QUESTIONS ||--o{ QUESTION_OPTIONS : "has"
    QUESTIONS ||--o{ QUESTION_TEST_CASES : "has"

    ASSIGNMENTS ||--o{ STUDENT_ATTEMPTS : "attempted by"
    STUDENT_PROFILES ||--o{ STUDENT_ATTEMPTS : "attempts"
    STUDENT_ATTEMPTS ||--o{ STUDENT_ANSWERS : "contains"
    ASSIGNMENT_QUESTIONS ||--o{ STUDENT_ANSWERS : "answered as"
    STUDENT_ATTEMPTS ||--o{ INTEGRITY_EVENTS : "emits"
    STUDENT_ATTEMPTS ||--o{ SUBMISSIONS : "produces"
    SUBMISSIONS ||--o{ EVALUATION_RESULTS : "yields"
    STUDENT_ANSWERS ||--o{ EVALUATION_RESULTS : "evaluated in"

    STUDENT_PROFILES ||--o{ SKILL_PROFILES : "has"
    SUBMISSIONS ||--o{ SIMILARITY_RESULTS : "compared in"
    STUDENT_ATTEMPTS ||--o{ AI_AGENT_RUNS : "triggers"
    SUBMISSIONS ||--o{ REPORTS : "reported in"
    ASSIGNMENTS ||--o{ REPORTS : "reported in"
    STUDENT_PROFILES ||--o{ REPORTS : "reported in"
    INTEGRITY_EVENTS ||--o{ INTEGRITY_REVIEWS : "reviewed via"
```

## Entity catalogue

| Table                  | Purpose | Key FKs |
|------------------------|---------|---------|
| `roles`                | Lookup of role names (`teacher`, `student`, `admin`). | — |
| `users`                | Identity + credentials + role. | `role_id -> roles.id` |
| `teacher_profiles`     | Teacher-specific attributes. | `user_id -> users.id` |
| `student_profiles`     | Student-specific attributes (roll no, batch). | `user_id -> users.id` |
| `assignments`          | Assignment/exam metadata, marks, duration, deadline, status. | `teacher_id -> teacher_profiles.id` |
| `questions`            | Question bank entry (mcq / descriptive / programming). | `created_by -> users.id`, `variant_group_id -> questions.id` |
| `question_options`     | MCQ options + correctness. | `question_id -> questions.id` |
| `question_test_cases`  | Programming test cases (visible + hidden). | `question_id -> questions.id` |
| `assignment_questions` | Join: which questions belong to an assignment, order, marks. | `assignment_id`, `question_id` |
| `student_attempts`     | One attempt session (timer, randomization seed, status). | `assignment_id`, `student_id` |
| `student_answers`      | Autosaved per-question answer payload. | `attempt_id`, `assignment_question_id` |
| `submissions`          | Finalised attempt submission + timing. | `attempt_id` |
| `evaluation_results`   | Per-answer score: deterministic and/or AI. | `submission_id`, `student_answer_id` |
| `skill_profiles`       | Topic-wise student mastery aggregates. | `student_id` |
| `integrity_events`     | Raw client-side signals (focus, paste, timing). | `attempt_id` |
| `similarity_results`   | Code/text similarity pairs with scores. | `submission_id` |
| `integrity_reviews`    | Human review outcome + appeal status. | `attempt_id`, `reviewed_by` |
| `ai_agent_runs`        | Audit of every agent invocation. | `attempt_id`, `submission_id` |
| `reports`              | Generated report artifacts (json/pdf ref). | polymorphic scope |
| `audit_logs`           | Security/audit trail of privileged actions. | `actor_user_id` |

## Conventions

- Primary keys: `id BIGSERIAL PRIMARY KEY` (or UUID where external exposure is needed).
- Timestamps: `created_at`, `updated_at TIMESTAMPTZ NOT NULL DEFAULT now()`.
- All FKs indexed; uniqueness enforced where required (e.g. one attempt per student per assignment unless `allow_retake`).
- Soft delete via `deleted_at TIMESTAMPTZ NULL` on user-generated content.
- Enums implemented as PostgreSQL `ENUM` or `CHECK` constraints (see `database/schema.sql`).

> The full DDL is authored in Phase 2. Phase 1 ships the diagram, conventions and a
> schema stub so the team can start against a frozen interface.
