# 🌸 Funeral AI — Automated Funeral Event Search System

## Project Overview

Funeral AI is a full-stack system that automatically retrieves funeral event details when a customer places a flower delivery order to a funeral home or church. Instead of operators manually searching the internet for service times, burial locations, and visitation details, an AI agent does it automatically.

---

## Problem Being Solved

When customers order funeral flowers, they often don't know:
- The exact service time
- The full address of the funeral home or church
- Visitation hours
- Burial location

Operators currently spend time manually searching the internet for each order. This is slow, error-prone, and not scalable.

---

## Solution

When an order is placed with **Location Type = Funeral Home or Church**, the system:
1. Removes the delivery address requirement from checkout
2. Creates an AI search task and adds it to a queue
3. A cron job runs every 30 minutes and triggers AI agents
4. The agent searches priority funeral websites, then falls back to broader internet search
5. Results are attached to the CRM task with status FOUND or NOT FOUND
6. The responsible operator is notified automatically

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14 (App Router) + React + TypeScript |
| Backend | Python 3.11 + FastAPI |
| Database | PostgreSQL (via SQLAlchemy + Alembic) |
| Queue | PostgreSQL-based queue (Redis-ready) |
| Scheduler | APScheduler (cron every 30 min) |
| AI Search | OpenAI GPT-4o (web search tool) |
| Web Scraping | BeautifulSoup4 + httpx |
| Demo Data | Excel (.xlsx) via openpyxl |
| CRM | Mock CRM (Excel) → swappable with real CRM |

---

## Project Structure

```
funeral-ai/
├── backend/
│   ├── main.py                  # FastAPI app entrypoint
│   ├── models.py                # SQLAlchemy + Pydantic models
│   ├── database.py              # PostgreSQL connection setup
│   ├── queue_service.py         # Queue: add, fetch, update tasks
│   ├── scheduler.py             # APScheduler cron job (every 30 min)
│   ├── agent/
│   │   ├── search_agent.py      # Main agent orchestration logic
│   │   ├── scrapers/
│   │   │   ├── legacy.py        # legacy.com scraper
│   │   │   ├── dignity.py       # dignitymemorial.com scraper
│   │   │   └── findagrave.py    # findagrave.com scraper
│   │   └── openai_search.py     # OpenAI GPT-4o fallback search
│   ├── crm/
│   │   └── mock_crm.py          # Excel read/write (openpyxl)
│   ├── notifications/
│   │   └── notifier.py          # Email/webhook notifications to operators
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── app/
│   │   ├── checkout/
│   │   │   └── page.tsx         # Checkout form with location type logic
│   │   └── dashboard/
│   │       └── page.tsx         # Operator dashboard (live order tracker)
│   ├── components/
│   │   ├── OrderForm.tsx        # Order submission form
│   │   ├── OrdersTable.tsx      # Live orders table with status badges
│   │   ├── StatusBadge.tsx      # FOUND / NOT FOUND / SEARCHING badges
│   │   └── DetailDrawer.tsx     # Expandable funeral details panel
│   ├── lib/
│   │   └── api.ts               # API client for backend calls
│   ├── package.json
│   └── .env.local.example
│
└── data/
    └── orders_demo.xlsx         # Mock CRM Excel data store
```

---

## Environment Variables

### Backend (`backend/.env`)

```env
DATABASE_URL=postgresql://user:password@localhost:5432/funeralai
OPENAI_API_KEY=sk-...
BING_SEARCH_API_KEY=...          # Optional: for Bing fallback
SCHEDULER_INTERVAL_MINUTES=30
MAX_RETRIES=3
OPERATOR_EMAIL=operator@company.com
```

### Frontend (`frontend/.env.local`)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## API Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| POST | `/orders` | Create new order, trigger queue if funeral |
| GET | `/orders` | List all orders (with status, search results) |
| GET | `/orders/{id}` | Get single order with full detail |
| GET | `/queue` | View current queue state |
| POST | `/queue/trigger` | Manually trigger cron (for testing) |
| GET | `/health` | Health check |

---

## AI Search Priority

```
1. legacy.com           → Search by first name + last name + state
2. dignitymemorial.com  → Backup scrape
3. findagrave.com       → Additional fallback
4. Bing Search API      → Broad internet search
5. OpenAI GPT-4o        → Final fallback with structured output parsing
```

---

## Order Status Flow

```
Customer submits order
        ↓
   [PENDING]
        ↓ (if Funeral Home or Church)
   [QUEUED]  ← added to AI search queue
        ↓ (cron job picks up)
  [SEARCHING] ← agent running
        ↓
   ┌────────────┐
   │            │
[FOUND]    [NOT_FOUND]
   │            │
   └──── CRM task updated + operator notified ────┘
```

---

## Database Schema

### `orders` table

| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| first_name | VARCHAR | Customer: deceased first name |
| last_name | VARCHAR | Customer: deceased last name |
| city | VARCHAR | City of service |
| state | VARCHAR(2) | State abbreviation |
| zip | VARCHAR | ZIP code |
| phone | VARCHAR | Customer phone |
| location_type | ENUM | Residence, Funeral Home, Church, etc. |
| funeral_home_name | VARCHAR | Optional: funeral home name |
| delivery_address | VARCHAR | Optional: only for non-funeral locations |
| status | ENUM | PENDING, QUEUED, SEARCHING, FOUND, NOT_FOUND |
| created_at | TIMESTAMP | |
| updated_at | TIMESTAMP | |

### `ai_search_queue` table

| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| order_id | UUID | FK → orders.id |
| retry_count | INT | Max 3 retries |
| status | ENUM | PENDING, PROCESSING, DONE, FAILED |
| result_json | JSONB | Structured funeral event data |
| created_at | TIMESTAMP | |

---

## Key Business Rules

- Address validation is **disabled** when Location Type is Funeral Home or Church
- Cron job runs **every 30 minutes** and picks up tasks created in the last 30 minutes
- Each failed search is **retried up to 3 times** before marking as NOT FOUND
- AI search must complete within **5 minutes per order**
- Customer PII must not be exposed beyond what is needed for search context

---

## Edge Cases Handled

- Multiple deceased persons with the same name → agent returns all matches with notes
- Funeral not yet published online → marked NOT FOUND, flagged for manual review
- Funeral websites unavailable → fallback chain activates automatically
- AI returns partial match → status set to NOT FOUND with notes, manual review
- Incorrect funeral home name provided → agent ignores name, searches by person only
- Missing city or state → agent uses ZIP to infer
- Cron job failure → APScheduler retries automatically; alerting on repeated failure
- OpenAI API failure → logged, task retried on next cron run

---

## Getting Started (Local Development)

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- OpenAI API key

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # Fill in your keys
alembic upgrade head            # Run DB migrations
uvicorn main:app --reload       # Start dev server on :8000
```

### Frontend Setup

```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev                     # Start dev server on :3000
```

### Run the Scheduler (separate terminal)

```bash
cd backend
python scheduler.py             # Starts cron, runs every 30 min
```

---

## Running Tests

```bash
cd backend
pytest tests/ -v

cd frontend
npm run test
```

---

## Contributing

This project follows the SDLC plan defined in `SDLC_PLAN.docx`. Each phase is built and tested independently before moving to the next. See that document for detailed requirements, acceptance criteria, and testing checklist per phase.

---

## License

Internal project — not for public distribution.
