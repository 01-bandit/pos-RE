from django.test import TestCase

from apps.accounts.models import Account
from apps.common.audit import record_audit
from apps.common.models import AuditLog


class AuditTests(TestCase):
    def test_record_audit_creates_entry(self):
        user = Account.objects.create_user(username="auditor", password="x")
        entry = record_audit(
            actor=user,
            action="sale_created",
            entity="sale",
            entity_id="INV-1",
            metadata={"total": "10.00"},
        )
        self.assertIsInstance(entry, AuditLog)
        self.assertEqual(entry.actor, user)
        self.assertEqual(entry.action, "sale_created")
        self.assertEqual(entry.metadata.get("total"), "10.00")
