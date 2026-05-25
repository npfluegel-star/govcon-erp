from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uuid

from app.config import settings
from app.database import engine, AsyncSessionLocal
from app.core.audit import register_audit_listeners, set_audit_context
from app.models import *  # noqa — ensures all models are registered with SQLAlchemy

from app.routers import (
    auth, organizations, users, employees, accounts, contracts,
    accounting_periods, timesheets, journal_entries, payroll,
    indirect_rates, compliance, reports,
)

app = FastAPI(
    title="GovCon ERP",
    description="DCAA-Compliant Accounting System for Small Government Contractors — SF 1408 Core",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register SQLAlchemy event listeners for immutable audit trail
register_audit_listeners()


@app.middleware("http")
async def audit_context_middleware(request: Request, call_next):
    """Inject request context into audit trail for every request."""
    # Extract user_id from token if present (best-effort, no hard failure)
    from app.core.auth import get_current_active_user
    from fastapi.security import OAuth2PasswordBearer

    user_id = None
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        try:
            from jose import jwt
            from app.config import settings
            token = auth_header.split(" ")[1]
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            sub = payload.get("sub")
            if sub:
                user_id = uuid.UUID(sub)
        except Exception:
            pass

    session_id = request.headers.get("X-Session-Id")
    ip = request.client.host if request.client else None
    user_agent = request.headers.get("User-Agent")

    set_audit_context(user_id, ip=ip, user_agent=user_agent, session_id=session_id)

    return await call_next(request)


# Register all routers
app.include_router(auth.router)
app.include_router(organizations.router)
app.include_router(users.router)
app.include_router(employees.router)
app.include_router(accounts.router)
app.include_router(contracts.router)
app.include_router(accounting_periods.router)
app.include_router(timesheets.router)
app.include_router(journal_entries.router)
app.include_router(payroll.router)
app.include_router(indirect_rates.router)
app.include_router(compliance.router)
app.include_router(reports.router)


@app.get("/health")
async def health_check():
    """Health check endpoint — verifies DB connectivity."""
    try:
        async with AsyncSessionLocal() as session:
            from sqlalchemy import text
            await session.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return JSONResponse(status_code=503, content={"status": "unhealthy", "error": str(e)})


@app.on_event("startup")
async def startup_event():
    """Seed FAR 31 reference data and create first admin org/user if not present."""
    from app.seed.far31_unallowable import seed_far31_codes
    from app.seed.govcon_coa import seed_govcon_coa
    from app.models.organization import Organization
    from app.models.user import User, UserRole
    from app.core.auth import get_password_hash
    from sqlalchemy import select

    try:
        async with AsyncSessionLocal() as session:
            await seed_far31_codes(session)

            # Create first org + admin user if no organizations exist
            result = await session.execute(select(Organization).limit(1))
            if result.scalar_one_or_none() is None:
                org = Organization(
                    name="My GovCon Company",
                    fiscal_year_start_month=10,  # Federal fiscal year default
                )
                session.add(org)
                await session.flush()  # Populate org.id before FK references

                admin = User(
                    organization_id=org.id,
                    email=settings.FIRST_ADMIN_EMAIL,
                    hashed_password=get_password_hash(settings.FIRST_ADMIN_PASSWORD),
                    first_name="Admin",
                    last_name="User",
                    role=UserRole.ADMIN,
                    is_active=True,
                )
                session.add(admin)
                await session.flush()

                await seed_govcon_coa(session, org.id)
                print(f"Created first organization '{org.name}' with admin {settings.FIRST_ADMIN_EMAIL}")

            await session.commit()
    except Exception as e:
        print(f"Warning: Startup seed failed: {e}")
