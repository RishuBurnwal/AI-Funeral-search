# Architecture Flow

## End-to-end Runtime Flow

Customer Checkout
-> Validate location type and delivery address rule
-> Create order
-> If location type is Funeral Home or Church, queue AI search task
-> Scheduler picks queued tasks every 30 minutes
-> Search priority
   1) legacy.com
   2) dignitymemorial.com
   3) findagrave.com
   4) OpenAI fallback
-> Normalize result fields
-> FOUND or NOT_FOUND
-> Update CRM task adapter
-> Send operator notification

## Debug Hotspots

1. Migration state
- Startup now enforces required table check.
- Alembic revision and table state can drift in local environments.

2. Search quality
- External source matching and parser quality determine FOUND rate.
- Candidate extraction quality is currently the main bottleneck.

3. Queue reliability
- Retry policy is bounded to 3 attempts.
- Failures become NOT_FOUND and notify operators.

4. Test isolation
- Tests are configured to run against dedicated test DB/artifact paths.
