# Contributing & Team Workflow

Four-member team. Each member owns specific modules and works on their own
feature branch. **Never** push unfinished work to `main` or `develop`.

## 1. Team & module ownership

| Member | Role | Owns |
|---|---|---|
| **1 – Team Leader** | Architecture, integration, auth, review, GitHub | `backend/app/api/v1/auth*`, `backend/app/core/*`, `backend/app/services/auth*`, repo config, CI |
| **2 – Frontend** | All UI | `frontend/**` (auth pages, teacher dashboard, student dashboard, exam interface, timer, reports UI) |
| **3 – Backend** | DB & APIs | `backend/app/models/*`, `backend/app/schemas/*`, `backend/app/services/{assignments,questions,attempts,submissions,evaluation,reports}*`, `backend/alembic/**`, `database/**` |
| **4 – AI/Agent** | AI & execution | `ai-service/**`, `execution-worker/**`, `backend/app/services/{ai,integrity}*` (client wrappers) |

**Ownership rule:** do not modify files outside your modules without a PR review
from the owner. Shared contracts (`docs/API_CONTRACTS.md`, `backend/app/schemas/`)
change only by agreement.

## 2. Branch model

```
main                ← stable, always deployable, protected
  └── develop       ← integration branch, green build required
        ├── feature/authentication
        ├── feature/teacher-dashboard
        ├── feature/student-dashboard
        ├── feature/assignment-management
        ├── feature/ai-evaluation
        └── feature/anti-cheating
```

Rules:
- Branch from `develop`; merge back to `develop` via PR.
- `develop` → `main` only for release/stable milestones (the leader merges).
- **Never force-push** shared branches (`main`, `develop`, others' features).
- Keep feature branches short-lived; rebase on `develop` before opening a PR.

## 3. Commit messages

Conventional Commits:

```
<type>(<scope>): <short imperative summary>
```

Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `perf`, `ci`.
Example: `feat(auth): add JWT refresh endpoint`.

Keep commits small and meaningful. One logical change per commit.

## 4. Pull requests

- Title = conventional commit style.
- Description: what, why, how tested, screenshots for UI.
- CI must be green before review.
- At least one reviewer (the module owner or the leader).
- Squash-merge into `develop`; delete the feature branch after merge.

## 5. Local setup

See [INSTALLATION.md](./INSTALLATION.md). Copy `.env.example` → `.env`.

## 6. Definition of Done (per change)

1. Real, working code (no stubs pretending to work).
2. Inputs validated (Pydantic schemas).
3. RBAC enforced on new endpoints.
4. Tests written and passing for the module.
5. `docs/API_CONTRACTS.md` updated if the contract changed.
6. No secrets committed; no duplicate components/APIs.
7. Existing APIs remain backward compatible (additive changes only).

## 7. Coordination

- Freeze API contracts at the start of each phase; announce changes in the PR.
- Integration owner (Member 1) resolves cross-module conflicts.
- Blockers are raised immediately rather than worked around silently.
