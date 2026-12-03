import unittest
from datetime import datetime, timezone
from pydantic import ValidationError
from app.schemas import DeclarationCreate, RuleSetApproval, AuditorReviewCreate

class WorkflowSchemaTests(unittest.TestCase):
    def test_declaration_requires_known_origin_value(self):
        with self.assertRaises(ValidationError):
            DeclarationCreate(
                supplier_id=1, bom_item_id=2, declaration_ref="SUP-001",
                declared_origin="maybe", declared_value=100,
                valid_from=datetime.now(timezone.utc),
            )

    def test_declaration_rejects_negative_value(self):
        with self.assertRaises(ValidationError):
            DeclarationCreate(
                supplier_id=1, bom_item_id=2, declaration_ref="SUP-001",
                declared_origin="domestic", declared_value=-10,
                valid_from=datetime.now(timezone.utc),
            )

    def test_rule_approval_requires_reason(self):
        with self.assertRaises(ValidationError):
            RuleSetApproval(approver="reviewer", approval_note="ok")

    def test_auditor_decision_is_constrained(self):
        with self.assertRaises(ValidationError):
            AuditorReviewCreate(reviewer="auditor", decision="maybe", comments="Reviewed")

if __name__ == "__main__":
    unittest.main()
