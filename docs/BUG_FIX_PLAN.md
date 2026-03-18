# Bug Fix Plan

## Current Health Snapshot

- Backend tests: PASS (5/5)
- Frontend tests: PASS (5/5)
- Frontend lint: PASS
- Frontend production build: PASS
- Sample Excel import: PASS (10/10 orders submitted, queue processed)
- Runtime issue rate from sample data: 0 FOUND / 10 NOT_FOUND

## Bugs Fixed In This Debug Session

1. **Test fixture corrupted runtime schema**
- Severity: High
- Symptom: After pytest, API startup failed with missing tables.
- Cause: Tests dropped tables in the same DB used by runtime app.
- Fix: Test suite now uses isolated environment paths and a dedicated test DB.
- Files:
  - backend/tests/conftest.py

2. **Sample importer migration edge-case failure**
- Severity: Medium
- Symptom: Migration step failed when legacy tables existed without clean Alembic state.
- Cause: `upgrade head` only, no recovery path for pre-existing table state.
- Fix: Added guarded migration flow in importer with fallback `alembic stamp head` when table-exists conflicts are detected.
- Files:
  - backend/scripts/process_sample_orders.py

## Open Bugs / Gaps To Fix Next

1. **Search quality too low on real sample orders (0 FOUND)**
- Severity: High
- Impact: Operationally useful results are not produced for sample dataset.
- Hypothesis:
  - Search engines return weak/mismatched candidate links.
  - Page parsers are heuristic and source-agnostic.
  - Actionable-result threshold may be too strict/too loose for real obituaries.
- Plan:
  1) Add per-source parser modules with DOM-aware extraction.
  2) Add confidence scoring and multi-candidate ranking.
  3) Store top-3 candidate evidence in queue result notes.
  4) Add offline fixture tests using saved HTML samples.

2. **Migration state drift can exist locally**
- Severity: Medium
- Impact: Alembic version can report head while required tables are missing.
- Plan:
  1) Add `scripts/repair_local_db.py` for safe local recovery.
  2) Add startup preflight endpoint with schema-check details.
  3) Add CI migration check: fresh DB -> upgrade head -> smoke query.

3. **Frontend dependency vulnerabilities**
- Severity: Medium
- Impact: Security maintenance risk.
- Evidence: npm audit reported multiple vulnerabilities.
- Plan:
  1) Run `npm audit` and capture package-level CVEs.
  2) Upgrade Next.js and transitive deps to patched versions.
  3) Re-run build/lint/tests after upgrades.

4. **Vite CJS deprecation warning during test run**
- Severity: Low
- Impact: Future tooling compatibility risk.
- Plan:
  1) Align vitest/vite configuration with ESM recommendation.
  2) Re-run test command and ensure warning is gone.

## Execution Plan (Two Iterations)

### Iteration 1 (Stability + Security)
1. Add local DB repair utility and migration CI check.
2. Upgrade frontend dependencies and eliminate known vulnerabilities.
3. Resolve Vitest CJS deprecation path.

### Iteration 2 (Search Accuracy)
1. Implement source-specific obituary parsers.
2. Add scoring/ranking and richer notes output.
3. Add parser fixture tests and acceptance benchmark (target FOUND rate threshold).

## Validation Checklist For Next Round

- `python -m pytest -q` passes
- `npm run test` passes
- `npm run lint` passes
- `npm run build` passes
- Sample importer run completes without migration/manual intervention
- Sample importer produces improved FOUND rate compared to current baseline (0/10)
