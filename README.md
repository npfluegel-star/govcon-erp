# GovCon ERP

**DCAA-Compliant Accounting System for Small Government Contractors**
SF 1408 Pre-Award Accounting System Adequacy Checklist — Scaffold v1

---

## Overview

GovCon ERP is a full-stack accounting and compliance system purpose-built to satisfy the SF 1408 Pre-Award Accounting System Adequacy Checklist and DFARS 252.242-7006. Designed for small government contractors (1–50 employees) pursuing cost-type contracts, SBIRs, and set-aside vehicles.

**Key compliance features:**
- Live SF 1408 readiness scoring across all 10 criteria
- Immutable audit trail (append-only, DB trigger enforced)
- DCAA-compliant timekeeping with contemporaneous enforcement
- Direct/indirect cost segregation enforced at DB and service layer
- Segregation of duties on journal entry approve/post
- Unallowable cost tracking (FAR 31.205 series) — never included in billing

---

## Quick Start

### Prerequisites

- Docker + Docker Compose
- OR: PostgreSQL 15, Redis 7, Python 3.11, Node.js 20

### With Docker Compose

```bash
cd govcon-erp

# Start all services
docker-compose up

# In a separate terminal: run migrations
docker-compose exec backend alembic upgrade head
```

- API: http://localhost:8000/docs
- Frontend: http://localhost:5173

### Local Development (without Docker)

#### Backend

```bash
cd backend

# Install dependencies (Python 3.11 required)
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env
# Edit .env with your database/redis URLs

# Run migrations
alembic upgrade head

# Start backend
uvicorn app.main:app --reload --port 8000
```

#### Frontend

```bash
cd frontend

npm install
npm run dev
```

### First Login

1. Create your organization via POST `/organizations/` with admin credentials
2. Login at http://localhost:5173/login with `admin@example.com` / `changeme`
3. The Chart of Accounts is auto-seeded on org creation
4. Navigate to `/compliance` to see your baseline SF 1408 score

---

## Architecture

### Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend API | FastAPI (async) + Python 3.11 |
| ORM | SQLAlchemy 2.0 async + asyncpg |
| Migrations | Alembic |
| Validation | Pydantic v2 |
| Database | PostgreSQL 15 |
| Cache/Queue | Redis 7 |
| Async Jobs | Celery + Redis |
| Auth | JWT (python-jose) + bcrypt |
| Frontend | React 18 + TypeScript + Vite |
| Styling | TailwindCSS v3 |
| Data Fetching | TanStack Query v5 |
| Forms | React Hook Form + Zod |
| Charts | Recharts |

### Monorepo Structure

```
govcon-erp/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app + middleware
│   │   ├── config.py            # Settings (pydantic-settings)
│   │   ├── database.py          # Async engine + session
│   │   ├── models/              # 19 SQLAlchemy models
│   │   ├── schemas/             # Pydantic v2 schemas
│   │   ├── routers/             # All API endpoints
│   │   ├── services/            # Business logic
│   │   └── core/
│   │       ├── auth.py          # JWT + RBAC
│   │       ├── audit.py         # Immutable audit trail engine
│   │       ├── compliance.py    # SF 1408 readiness scorer
│   │       └── indirect_rates.py # Pool calculation engine
│   ├── alembic/                 # Database migrations
│   └── tests/                   # pytest test suite
└── frontend/
    └── src/
        ├── pages/               # All page components
        ├── components/          # Shared components
        ├── hooks/               # Custom React hooks
        └── services/            # API client
```

---

## SF 1408 Compliance

The system evaluates each of the 10 SF 1408 criteria in real time:

| Criterion | What We Check |
|-----------|---------------|
| 1 | COA segregates direct, indirect, unallowable accounts |
| 2 | Direct cost GL lines have contract_id populated |
| 3 | Indirect rate pools configured with allocation method |
| 4 | Journal entries exist and are posted; periods configured |
| 5 | Timesheets submitted, approved, and certified |
| 6 | Labor distribution runs reconciled to payroll |
| 7 | Accounting periods closed monthly |
| 8 | Unallowable accounts exist; zero unallowable on contracts |
| 9 | CLINs defined on active contracts |
| 10 | Pre-contract costs flagged separately |

---

## Critical Enforcement Rules

These constraints are enforced at **both** the database and service layer:

1. **Direct costs require a contract.** `cost_type=DIRECT` journal entry lines without `contract_id` are rejected.
2. **Indirect costs cannot be linked to a contract.** `cost_type=INDIRECT` or `UNALLOWABLE` with a `contract_id` is rejected.
3. **Journal entries must balance.** Sum of debits must equal sum of credits — enforced in Pydantic and before any DB write.
4. **Segregation of duties.** JE creator ≠ approver, approver ≠ poster. Enforced at the API level.
5. **Timesheet immutability.** Once `CERTIFIED`, entries are immutable. Corrections require a new correcting entry referencing the original.
6. **Contemporaneous timekeeping.** `work_date` cannot be > 7 days in the past at time of entry. Warning at 3 days.
7. **Audit trail is append-only.** PostgreSQL trigger raises an exception on any `UPDATE` or `DELETE` on `audit_log`.

---

## Database Schema

### 19 Tables

- `organizations` — multi-tenant root
- `users` — role-based: ADMIN, CONTROLLER, MANAGER, EMPLOYEE, AUDITOR_READ_ONLY
- `employees` — separate from users (not all employees have system login)
- `chart_of_accounts` — direct/indirect/unallowable/general cost types
- `contracts` + `contract_clins` — full CLIN registry
- `accounting_periods` — OPEN → CLOSED → LOCKED lifecycle
- `journal_entries` + `journal_entry_lines` — full GL with balance enforcement
- `timesheets` + `timesheet_entries` — DCAA-compliant timekeeping
- `payroll_imports` + `payroll_line_items` — payroll ingestion
- `labor_distribution_runs` — distribution to contracts/pools
- `indirect_rate_pools` + `indirect_rate_calculations` — pool rate engine
- `far31_unallowable_codes` — FAR 31.205 reference data (pre-seeded)
- `audit_log` — immutable audit trail (append-only trigger)
- `sf1408_readiness_snapshots` — compliance score history

---

## API Documentation

Full interactive docs available at http://localhost:8000/docs when running.

### Key Endpoints

```
POST   /auth/token                           Login
GET    /compliance/sf1408                    Live readiness score
GET    /compliance/audit-trail               Audit trail viewer
POST   /timesheets/{id}/certify              Employee certification (makes immutable)
POST   /timesheets/{id}/entries/{id}/correct Correcting entry on certified TS
POST   /journal-entries/{id}/approve         Approve (must not be creator)
POST   /journal-entries/{id}/post            Post (must not be creator)
GET    /reports/contract-cost-summary        Cost summary (JSON or CSV)
GET    /accounts/summary                     GL balances by account
```

---

## Running Tests

```bash
cd backend
pytest tests/ -v
```

30 tests covering:
- Timekeeping immutability and contemporaneous rules
- Journal entry balance and debit/credit constraints
- SF 1408 Criterion 1 direct/indirect constraint enforcement
- Audit trail append-only architecture

---

## Environment Variables

Copy `backend/.env.example` to `backend/.env` and configure:

```
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/govcon_erp
REDIS_URL=redis://localhost:6379
SECRET_KEY=<generate with: openssl rand -hex 32>
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
FIRST_ADMIN_EMAIL=admin@example.com
FIRST_ADMIN_PASSWORD=changeme
CORS_ORIGINS=http://localhost:5173
```

---

## Regulatory References

- **SF 1408** — Pre-Award Survey of Prospective Contractor Accounting System
- **DFARS 252.242-7006** — Accounting System Administration
- **FAR 31.205** — Selected Costs (unallowable cost categories)
- **DCAA ICF** — DCAA Internal Control Framework for timekeeping
