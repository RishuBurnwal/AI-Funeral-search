# Backend Setup

## 1) Create virtual environment

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
```

## 2) Install dependencies

```bash
pip install -r requirements.txt
```

For tests:

```bash
pip install -r requirements-dev.txt
```

## 3) Configure environment

```bash
copy .env.example .env
```

Edit `.env` values, especially:
- `DATABASE_URL`
- `OPENAI_API_KEY`
- `OPERATOR_EMAIL`

## 4) Run migrations

```bash
python -m alembic upgrade head
```

## 5) Run API

```bash
uvicorn main:app --reload --port 8000
```

## 6) Endpoints

- `GET /health`
- `POST /api/orders`
- `GET /api/orders`
- `GET /api/orders/{id}`
- `GET /api/queue`
- `POST /api/queue/trigger`

## 7) Run tests

```bash
python -m pytest -q
```

## 8) Run sample Excel import test

Place Sample_orders.xlsx at the repository root, then run:

```bash
python scripts/process_sample_orders.py
```

This command will:
- run migrations
- read rows from Sample_orders.xlsx
- submit mapped orders through the API
- trigger queue processing once
- print import and queue summary

## Notes

- API startup now enforces migration-first schema readiness and fails fast if required tables are missing.
- Backend tests run against an isolated test database and isolated test artifact files.
- The scheduler runs every 30 minutes via APScheduler.
- If SMTP is not configured, notifications are written to `backend/data/notifications.log`.
- CRM updates are written to `backend/data/orders_demo.xlsx`.
