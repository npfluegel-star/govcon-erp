"""
Immutable audit trail engine.
SQLAlchemy event listeners write to audit_log automatically.
The DB trigger (in migration) prevents any UPDATE/DELETE on audit_log.
"""
import uuid
from datetime import datetime, timezone
from typing import Any
from contextvars import ContextVar
from sqlalchemy import event, inspect
from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog, AuditAction

# Thread-local (async-safe via ContextVar) audit context
_audit_user_id: ContextVar[uuid.UUID | None] = ContextVar("audit_user_id", default=None)
_audit_ip: ContextVar[str | None] = ContextVar("audit_ip", default=None)
_audit_user_agent: ContextVar[str | None] = ContextVar("audit_user_agent", default=None)
_audit_session_id: ContextVar[str | None] = ContextVar("audit_session_id", default=None)

AUDITED_TABLES = {
    "timesheets",
    "timesheet_entries",
    "journal_entries",
    "journal_entry_lines",
    "contracts",
    "employees",
    "chart_of_accounts",
    "payroll_imports",
}


def set_audit_context(
    user_id: uuid.UUID | None,
    ip: str | None = None,
    user_agent: str | None = None,
    session_id: str | None = None,
):
    _audit_user_id.set(user_id)
    _audit_ip.set(ip)
    _audit_user_agent.set(user_agent)
    _audit_session_id.set(session_id)


def _get_table_name(instance) -> str | None:
    try:
        return instance.__tablename__
    except AttributeError:
        return None


def _serialize_state(instance) -> dict:
    """Serialize model instance to dict for audit storage."""
    result = {}
    for col in inspect(instance.__class__).mapper.column_attrs:
        val = getattr(instance, col.key, None)
        if val is not None and not isinstance(val, (str, int, float, bool)):
            val = str(val)
        result[col.key] = val
    return result


def _write_audit_log(session, instance, action: AuditAction, old_values=None, new_values=None, summary: str = ""):
    table_name = _get_table_name(instance)
    if table_name not in AUDITED_TABLES:
        return

    user_id = _audit_user_id.get()
    if user_id is None:
        # System operation — use a sentinel UUID
        user_id = uuid.UUID("00000000-0000-0000-0000-000000000000")

    org_id = getattr(instance, "organization_id", None)
    record_id = getattr(instance, "id", None)
    if record_id is None:
        return

    log_entry = AuditLog(
        organization_id=org_id or uuid.UUID("00000000-0000-0000-0000-000000000000"),
        table_name=table_name,
        record_id=record_id,
        action=action,
        changed_by=user_id,
        changed_at=datetime.now(timezone.utc),
        ip_address=_audit_ip.get(),
        user_agent=_audit_user_agent.get(),
        old_values=old_values,
        new_values=new_values,
        change_summary=summary,
        session_id=_audit_session_id.get(),
    )
    session.add(log_entry)


def register_audit_listeners():
    """Register SQLAlchemy event listeners for automatic audit logging."""
    from sqlalchemy import event
    from sqlalchemy.orm import Session

    @event.listens_for(Session, "after_bulk_insert")
    def receive_after_bulk_insert(update_context):
        pass  # Bulk inserts go through service layer explicitly

    @event.listens_for(Session, "before_flush")
    def before_flush(session, flush_context, instances):
        for instance in session.new:
            table_name = _get_table_name(instance)
            if table_name in AUDITED_TABLES:
                new_vals = _serialize_state(instance)
                _write_audit_log(
                    session, instance, AuditAction.INSERT,
                    new_values=new_vals,
                    summary=f"New {table_name} record created",
                )

        for instance in session.dirty:
            table_name = _get_table_name(instance)
            if table_name in AUDITED_TABLES:
                old_vals = {}
                new_vals = _serialize_state(instance)
                # Capture changed attributes
                changes = []
                insp = inspect(instance)
                for attr in insp.attrs:
                    hist = attr.history
                    if hist.has_changes():
                        old = hist.deleted[0] if hist.deleted else None
                        new = hist.added[0] if hist.added else None
                        if old != new:
                            old_vals[attr.key] = str(old) if old is not None else None
                            changes.append(f"{attr.key}: {old!r} → {new!r}")

                summary = f"{table_name} updated: {'; '.join(changes[:5])}"
                _write_audit_log(
                    session, instance, AuditAction.UPDATE,
                    old_values=old_vals,
                    new_values=new_vals,
                    summary=summary,
                )

        for instance in session.deleted:
            table_name = _get_table_name(instance)
            if table_name in AUDITED_TABLES:
                old_vals = _serialize_state(instance)
                _write_audit_log(
                    session, instance, AuditAction.DELETE,
                    old_values=old_vals,
                    summary=f"{table_name} record deleted",
                )
