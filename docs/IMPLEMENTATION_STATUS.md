# Implementation Status (Phase 1)

## Completed

- Backend FastAPI app scaffold with health, orders, queue, and manual queue trigger routes.
- Checkout validation rule implemented in backend and frontend:
  - Delivery address optional for Church/Funeral Home.
  - Delivery address required for all other location types.
- Queue task creation on order submit for Church/Funeral Home orders.
- Queue stores required task snapshot fields:
  - order_id, first_name, last_name, city, state, funeral_home_name.
- Order submission now syncs initial order/task status to CRM adapter.
- APScheduler manager added with 30-minute interval execution.
- Queue processing job added with sequential handling.
- AI search orchestration added with source priority:
  1. legacy.com
  2. dignitymemorial.com
  3. findagrave.com
  4. OpenAI API fallback
- Scraper pipeline now attempts page-level extraction for visitation, service, burial, date/time, and address hints.
- Retry behavior implemented (up to 3 attempts in same scheduler run).
- Final status mapping:
  - FOUND when actionable data identified.
  - NOT_FOUND when attempts exhausted.
- CRM integration:
  - Mock Excel adapter writes/upserts task results.
  - Real CRM placeholder adapter contract included for future vendor integration.
- Notifications:
  - Email sender when SMTP is configured.
  - Local log fallback otherwise.
- Alembic migration scaffolding and initial schema migration added and validated.
- App startup now enforces schema readiness (migration-first) instead of auto-creating tables.
- Backend acceptance tests added and passing for core AC flows.
- Frontend checkout validation unit tests added and passing.
- Excel sample-order importer script added for end-to-end batch validation with real worksheet input.
- Frontend Next.js pages implemented:
  - Home
  - Checkout
  - Dashboard

## Remaining for next phase

- Add domain-specific parser improvements per source site for higher extraction precision.
- Add stronger observability and alerting.
- Replace real CRM placeholder with concrete vendor API adapter when details are available.
