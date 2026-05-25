"""
Tests for audit trail integrity:
- AuditLog model has no updated_at field (append-only enforced at model level)
- Audit actions are correctly categorized
- DFARS compliance properties of the table
"""
import uuid
import pytest
from app.models.audit_log import AuditLog, AuditAction


class TestAuditLogModel:
    def test_audit_log_has_no_updated_at(self):
        """The audit_log table must not have an updated_at column — it's append-only."""
        columns = [c.name for c in AuditLog.__table__.columns]
        assert "updated_at" not in columns, (
            "audit_log must NOT have an updated_at column — "
            "this table is append-only per DFARS 252.242-7006"
        )

    def test_audit_log_has_no_soft_delete(self):
        """No is_deleted or deleted_at column allowed on audit_log."""
        columns = [c.name for c in AuditLog.__table__.columns]
        assert "is_deleted" not in columns
        assert "deleted_at" not in columns

    def test_all_audit_actions_defined(self):
        expected = {"INSERT", "UPDATE", "DELETE", "VIEW_SENSITIVE"}
        actual = {a.value for a in AuditAction}
        assert expected == actual

    def test_audit_log_primary_key_is_uuid(self):
        """PK must be UUID to prevent sequential ID guessing."""
        pk_cols = [c for c in AuditLog.__table__.columns if c.primary_key]
        assert len(pk_cols) == 1
        from sqlalchemy.dialects.postgresql import UUID
        assert isinstance(pk_cols[0].type, UUID)

    def test_audit_log_has_required_compliance_fields(self):
        """DFARS 252.242-7006 requires these fields on every audit record."""
        columns = {c.name for c in AuditLog.__table__.columns}
        required = {"id", "organization_id", "table_name", "record_id", "action",
                    "changed_by", "changed_at", "old_values", "new_values", "change_summary"}
        missing = required - columns
        assert not missing, f"Missing required audit fields: {missing}"

    def test_audit_log_ip_address_field_present(self):
        """IP address must be captured for DFARS compliance."""
        columns = {c.name for c in AuditLog.__table__.columns}
        assert "ip_address" in columns

    def test_create_audit_log_entry(self):
        """Verify AuditLog object can be created with required fields."""
        log = AuditLog(
            organization_id=uuid.uuid4(),
            table_name="timesheets",
            record_id=uuid.uuid4(),
            action=AuditAction.UPDATE,
            changed_by=uuid.uuid4(),
            change_summary="Timesheet hours changed from 8.0 to 7.5",
        )
        assert log.action == AuditAction.UPDATE
        assert log.table_name == "timesheets"
