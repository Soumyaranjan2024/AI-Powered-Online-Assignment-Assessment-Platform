# Phase-wise Implementation Checklist

Track progress here. A phase is complete only when its deliverables are merged to
`develop`, tested, and reported.

Legend: `[ ]` todo · `[x]` done · `(owner)`

---

## PHASE 1 — Repository inspection, architecture & project setup

- [x] Inspect repository, git status, branches (Member 1)
- [x] Verify tooling: git, Python, Node, Docker (Member 1)
- [x] System architecture document (Member 1) → `docs/ARCHITECTURE.md`
- [x] Database ER diagram (Member 1) → `docs/ER_DIAGRAM.md`
- [x] Database documentation (Member 3) → `docs/DATABASE.md`
- [x] API contracts between members (Member 1) → `docs/API_CONTRACTS.md`
- [x] Frontend/backend folder structures (Member 1)
- [x] GitHub branch & contribution instructions (Member 1) → `docs/CONTRIBUTING.md`
- [x] Installation instructions → `docs/INSTALLATION.md`
- [x] Root files: `README.md`, `.gitignore`, `.env.example`, `docker-compose.yml`
- [x] Scaffold backend (FastAPI) with health endpoint (Member 1)
- [x] Scaffold frontend (React + Vite + TS) with health check UI (Member 2)
- [x] Scaffold `ai-service/`, `execution-worker/`, `database/`, `tests/`
- [x] Verify backend and frontend start successfully
- [x] Create `develop` + feature branches (Member 1)
- [x] CI pipeline: backend `pytest` + frontend build on PRs (Member 1)

## PHASE 2 — Database & authentication (Member 1 + 3)

- [ ] `roles`, `users`, `teacher_profiles`, `student_profiles` models + migrations
- [ ] Password hashing (bcrypt), JWT access + refresh
- [ ] `/auth/register|login|refresh|me|logout`
- [ ] RBAC dependency (role guard)
- [ ] Seed script (roles + optional demo users)
- [ ] Tests: auth flows, RBAC denials

## PHASE 3 — Teacher & student dashboards (Member 2)

- [ ] Auth pages, route guards, token storage/refresh
- [ ] Teacher dashboard shell (assignments list, create)
- [ ] Student dashboard shell (available assignments)
- [ ] Reusable UI components (Button, Input, Card, Table, Modal)
- [ ] API client layer + typed models generated from OpenAPI

## PHASE 4 — Assignment creation & question upload (Member 2 + 3)

- [ ] `assignments`, `questions`, `question_options`, `question_test_cases`, `assignment_questions` models
- [ ] Assignment CRUD + publish validation (marks sum)
- [ ] Question CRUD (mcq / descriptive / programming) + bank
- [ ] Attach/detach questions with order + marks
- [ ] Teacher UI: create assignment, add questions, publish
- [ ] Tests

## PHASE 5 — Examination interface, timer & autosave (Member 2 + 3)

- [ ] Attempt start/resume, server-side timer, randomization
- [ ] MCQ + descriptive UI; Monaco for programming
- [ ] Autosave per question + heartbeat
- [ ] Question navigator, submit confirmation
- [ ] Tests

## PHASE 6 — Submission & deterministic evaluation (Member 3)

- [ ] `student_attempts`, `student_answers`, `submissions`, `evaluation_results` models
- [ ] MCQ scoring (exact), programming via execution-worker test cases
- [ ] Submission pipeline + status machine
- [ ] `POST /attempts/{id}/submit`, result endpoint
- [ ] Tests (deterministic, no LLM needed)

## PHASE 7 — AI answer evaluation & skill-gap (Member 4)

- [ ] `ai-service` LLM client, structured output + tool calling
- [ ] Answer Evaluation agent (rubric-based, teacher-reviewable)
- [ ] Student Performance agent (skill gaps, repeated mistakes, plan)
- [ ] `skill_profiles`, `ai_agent_runs` persistence
- [ ] Teacher review UI for AI scores
- [ ] Tests with mocked LLM

## PHASE 8 — Anti-cheating & integrity monitoring (Member 4 + 2)

- [ ] Frontend signals: fullscreen, focus, paste, copy, timing
- [ ] `integrity_events`, `similarity_results`, `integrity_reviews` models
- [ ] Similarity analysis; integrity agent (advisory only)
- [ ] Teacher monitoring dashboard + review queue
- [ ] Student appeal flow; clear monitoring notice
- [ ] Tests

## PHASE 9 — AI teacher assistant & question generation (Member 4)

- [ ] Generate questions from topics (+ MCQs/options, difficulty suggestions)
- [ ] Rubric generation; equivalent variants
- [ ] Teacher approval workflow before publish
- [ ] Tests with mocked LLM

## PHASE 10 — Reports, analytics, testing & deployment (All)

- [ ] Report agent + `reports` model + download
- [ ] Class/student analytics endpoints + UI
- [ ] Full test pass (unit + integration), coverage report
- [ ] CI pipeline; deployment config; final docs
- [ ] Release `develop` → `main`
