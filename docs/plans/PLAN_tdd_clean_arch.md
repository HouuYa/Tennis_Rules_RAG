# PLAN: Apply TDD & Clean Architecture

Status: Phase 1 in progress

## Overview
Apply Test-Driven Development and a light-weight Clean Architecture to the ETL pipeline. Deliver incrementally in phases; each phase follows TDD (Red-Green-Refactor). Quality gates documented per phase.

## Phases
- [x] Phase 1 — Test infra & first unit tests
  - Goal: Add pytest, create unit tests for chunking, and verify test CI.
  - Deliverables: `requirements-dev.txt`, `pytest.ini`, `tests/test_chunker.py`, `tennis_rag.usecases.chunker`.
  - Success: Tests pass locally & in CI.

- [ ] Phase 2 — Refactor to Clean Architecture
  - Goal: Move responsibilities into `domain`, `usecases`, `infra`, `app` layers; adapt ETL to use interfaces.
  - TDD: Write tests for each new module, implement minimal code.

- [ ] Phase 3 — External adapters (Gemini/Supabase) as interfaces
  - Goal: Create `infra/gemini_client` and `infra/supabase_gateway` with unit tests (mocked network).
  - TDD: Tests assert contracts and error handling.

- [ ] Phase 4 — E2E tests & CI quality gates
  - Goal: Add E2E test with local deterministic embeddings; add GitHub Actions to run tests and coverage.
  - Success: CI runs tests, coverage check passes.

## Quality Gates (per phase)
- Tests written first and fail
- Tests pass after implementation
- Coverage not decreased for business logic
- No regressions

## Notes
- Starting branch: `feature/tdd-clean-arch`
- Tools: `pytest`, `pytest-cov`, `pytest-mock` (dev)

**Instructions**: I will proceed sequentially per phase after your confirmation. Phase 1 has been implemented (tests & chunker). Ready to continue to Phase 2.
