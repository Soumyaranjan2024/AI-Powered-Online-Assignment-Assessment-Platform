# Cross-service integration tests

Unit tests live inside each service:
- `backend/tests/`
- `ai-service/tests/` (added in Phase 7)
- `execution-worker/tests/` (added in Phase 6)

This directory is reserved for **integration tests** that exercise more than one
service together (e.g. backend → execution-worker → database), added in Phase 10.
