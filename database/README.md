# Database

PostgreSQL 16 schema assets for the platform.

## Files

| File | Purpose |
|---|---|
| `schema.sql` | Canonical DDL (bootstrap / onboarding). Authored in **Phase 2**. |
| `seed.sql` | Reference data (roles) + optional demo data. Authored in **Phase 2**. |

## Status

Phase 1 ships this directory as a placeholder. The authoritative schema is
produced by Alembic migrations in [`../backend/alembic/`](../backend/alembic) during
Phase 2 and mirrored into `schema.sql` for review and manual bootstrap.

## Local database

```powershell
docker compose up -d postgres
```

Connection settings come from the root `.env` (`DATABASE_URL`). Full table
specifications and indexing strategy: [../docs/DATABASE.md](../docs/DATABASE.md).
