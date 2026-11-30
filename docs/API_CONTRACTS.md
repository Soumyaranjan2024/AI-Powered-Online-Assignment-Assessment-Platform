# API Contracts

Base URL (dev): `http://localhost:8000/api/v1`
Auth: `Authorization: Bearer <access_token>` on all protected routes.
Interactive docs: `http://localhost:8000/docs` (Swagger) and `/redoc`.

This file is the **contract between the four team members**. Change it via PR +
agreement before changing an implemented endpoint.

Legend: 🔓 public · 🎓 teacher · 📚 student · 🛡️ admin

---

## Auth (`feature/authentication` — Member 1)

| Method | Path | Who | Request | Response |
|---|---|---|---|---|
| POST | `/auth/register` | 🔓 | `{email, password, full_name, role}` | `{id, email, full_name, role}` |
| POST | `/auth/login` | 🔓 | `{email, password}` | `{access_token, refresh_token, token_type, role}` |
| POST | `/auth/refresh` | 🔓 | `{refresh_token}` | `{access_token, token_type}` |
| GET | `/auth/me` | any | — | `{id, email, full_name, role, profile}` |
| POST | `/auth/logout` | any | — | `204` |

## Assignments (`feature/assignment-management` — Member 3, UI by Member 2)

| Method | Path | Who | Notes |
|---|---|---|---|
| POST | `/assignments` | 🎓 | create draft |
| GET | `/assignments` | 🎓 | own assignments (list, paginated) |
| GET | `/assignments/{id}` | 🎓 owner | full detail incl. questions |
| PATCH | `/assignments/{id}` | 🎓 owner | only while `draft` |
| POST | `/assignments/{id}/publish` | 🎓 owner | validates marks sum, locks |
| POST | `/assignments/{id}/close` | 🎓 owner | stop accepting attempts |
| DELETE | `/assignments/{id}` | 🎓 owner | draft only (soft delete) |
| GET | `/assignments/available` | 📚 | published + within deadline |
| GET | `/assignments/{id}/monitor` | 🎓 owner | live attempt dashboard |
| GET | `/assignments/{id}/analytics` | 🎓 owner | class-level aggregates |

## Questions (`feature/assignment-management` — Member 3)

| Method | Path | Who | Notes |
|---|---|---|---|
| POST | `/questions` | 🎓 | create in bank; `type` ∈ mcq/descriptive/programming |
| GET | `/questions` | 🎓 | own bank (+ filters by type/topic) |
| GET | `/questions/{id}` | 🎓 | detail (hidden test cases excluded) |
| PATCH | `/questions/{id}` | 🎓 | update |
| DELETE | `/questions/{id}` | 🎓 | if unused |
| POST | `/assignments/{id}/questions` | 🎓 | attach question `{question_id, order_index, marks}` |
| DELETE | `/assignments/{id}/questions/{aqId}` | 🎓 | detach |

## Attempts / Examination (`feature/student-dashboard` Member 2 UI · Member 3 API)

| Method | Path | Who | Notes |
|---|---|---|---|
| POST | `/attempts` | 📚 | start `{assignment_id}` → returns attempt + questions (randomized, hidden tests stripped) |
| GET | `/attempts/{id}` | 📚 owner | resume; server-computed remaining time |
| PUT | `/attempts/{id}/answers/{aqId}` | 📚 owner | autosave one answer |
| POST | `/attempts/{id}/heartbeat` | 📚 owner | liveness + timing analysis |
| POST | `/attempts/{id}/integrity-events` | 📚 owner | batch of client signals |
| POST | `/attempts/{id}/submit` | 📚 owner | finalise; triggers scoring pipeline |
| GET | `/attempts/{id}/result` | 📚 owner | marks + AI feedback (when evaluated) |

## Submissions & Evaluation (`feature/assignment-management` — Member 3)

| Method | Path | Who | Notes |
|---|---|---|---|
| GET | `/submissions/{id}` | 🎓 owner / 📚 owner | detail |
| POST | `/submissions/{id}/evaluate` | 🎓 | (re)run deterministic + AI evaluation |
| GET | `/submissions/{id}/evaluation` | 🎓 owner | per-question results |
| PATCH | `/evaluation-results/{id}` | 🎓 | teacher override `{score, feedback}` |

## AI (`feature/ai-evaluation` — Member 4)

Internal (backend → ai-service, `AI_SERVICE_URL`):

| Method | Path | Notes |
|---|---|---|
| POST | `/agents/evaluate-answer` | descriptive answer + rubric → structured score |
| POST | `/agents/skill-gap` | student history → weak/strong topics + plan |
| POST | `/agents/integrity-analysis` | integrity events + similarity → advisory report |
| POST | `/agents/generate-questions` | topic → draft questions (teacher approves) |
| POST | `/agents/generate-report` | aggregates → narrative report |
| GET | `/health` | liveness + model config |

## Execution worker (`feature/ai-evaluation` — Member 4)

Internal (backend → execution-worker, `EXECUTION_WORKER_URL`):

| Method | Path | Notes |
|---|---|---|
| POST | `/execute` | `{language, source_code, stdin?, timeout_s?}` → `{stdout, stderr, exit_code, timed_out}` |
| POST | `/run-tests` | `{language, source_code, test_cases[]}` → per-case pass/fail (hidden cases evaluated server-side) |
| GET | `/health` | liveness + supported languages |

## Reports (`feature/assignment-management` + AI — Members 3 & 4)

| Method | Path | Who | Notes |
|---|---|---|---|
| POST | `/reports` | 🎓 | `{scope, assignment_id?, student_id?, format}` → report record |
| GET | `/reports` | 🎓 | list own reports |
| GET | `/reports/{id}` | 🎓 owner | metadata + content |
| GET | `/reports/{id}/download` | 🎓 owner | file stream |

## Integrity review (`feature/anti-cheating` — Member 4 API, Teacher UI Member 2)

| Method | Path | Who | Notes |
|---|---|---|---|
| GET | `/integrity/attempts/{id}` | 🎓 owner | events + similarity + advisory summary |
| GET | `/integrity/reviews` | 🎓 | queue of attempts needing review |
| POST | `/integrity/reviews/{attemptId}` | 🎓 | `{decision, notes}` |
| POST | `/integrity/appeals/{attemptId}` | 📚 owner | student appeal |

---

## Conventions

- All list endpoints: `?page=1&size=20` → `{items, total, page, size}`.
- Errors: `{detail: string|object}` with correct HTTP status (`400/401/403/404/409/422`).
- Timestamps ISO-8601 UTC.
- IDs are integers in JSON.
- Pagination, filtering and sorting are additive — never breaking.
