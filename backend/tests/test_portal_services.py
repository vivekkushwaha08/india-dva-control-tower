import unittest
from datetime import datetime, timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app import models, schemas
from app.db import Base
from app.modules import auditor_service, supplier_service

class PortalServiceTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
        Base.metadata.create_all(self.engine)
        self.db = Session(self.engine)
        org = models.Organisation(name="Manufacturer One")
        self.db.add(org); self.db.flush()
        self.org_id = org.id
        product = models.Product(organisation_id=org.id, sku="SKU-01", name="Product One", category="Electronics")
        supplier = models.Supplier(organisation_id=org.id, name="Supplier One", country_code="IN")
        self.db.add_all([product, supplier]); self.db.flush()
        self.supplier_id = supplier.id
        revision = models.ProductRevision(product_id=product.id, revision="A")
        self.db.add(revision); self.db.flush()
        bom = models.BomItem(revision_id=revision.id, part_number="PART-01", description="Component", supplier_id=supplier.id, quantity=2, unit_cost=10, origin_status="unknown", cost_component="material")
        self.db.add(bom); self.db.flush()
        self.bom_id = bom.id
        self.revision_id = revision.id
        self.product_id = product.id
        rule = models.RuleSet(code="TEST-RULE", version="1", scheme_name="Test", category="Electronics", effective_from=datetime(2026,1,1,tzinfo=timezone.utc), source_reference="test source", methodology={"basis":"test"}, approved=True)
        self.db.add(rule); self.db.flush()
        run = models.CalculationRun(revision_id=revision.id, rule_set_id=rule.id, status="pending_auditor_review", input_snapshot={}, output_snapshot={"qualification_status":"NOT_ASSESSED"})
        self.db.add(run); self.db.flush()
        self.run_id = run.id
        self.db.commit()

    def tearDown(self):
        self.db.close()
        self.engine.dispose()

    def test_supplier_only_sees_assigned_bom_lines(self):
        assignments = supplier_service.list_assignments(self.db, self.supplier_id)
        self.assertEqual(len(assignments), 1)
        self.assertEqual(assignments[0]["bom_item_id"], self.bom_id)

    def test_supplier_declaration_is_created_for_assigned_bom(self):
        payload = schemas.DeclarationCreate(
            supplier_id=self.supplier_id, bom_item_id=self.bom_id,
            declaration_ref="DECL-001", declared_origin="domestic", declared_value=10,
            valid_from=datetime(2026,1,1,tzinfo=timezone.utc), submitted_by="supplier-test",
        )
        result = supplier_service.submit_declaration(self.db, self.supplier_id, payload)
        self.assertEqual(result["status"], "submitted")
        self.assertEqual(len(supplier_service.list_declarations(self.db, self.supplier_id)), 1)

    def test_supplier_cannot_submit_for_another_supplier(self):
        payload = schemas.DeclarationCreate(
            supplier_id=self.supplier_id + 100, bom_item_id=self.bom_id,
            declaration_ref="DECL-002", declared_origin="domestic", declared_value=10,
            valid_from=datetime(2026,1,1,tzinfo=timezone.utc),
        )
        with self.assertRaises(Exception):
            supplier_service.submit_declaration(self.db, self.supplier_id, payload)

    def test_auditor_queue_includes_exception_counts_and_detail(self):
        self.db.add(models.ExceptionItem(organisation_id=self.org_id, revision_id=self.revision_id, calculation_run_id=self.run_id, code="MISSING_EVIDENCE", severity="high", description="Evidence missing"))
        self.db.commit()
        queue = auditor_service.review_queue(self.db, self.org_id)
        self.assertEqual(queue[0]["run_id"], self.run_id)
        self.assertEqual(queue[0]["open_exceptions"], 1)
        detail = auditor_service.run_detail(self.db, self.run_id)
        self.assertEqual(detail["exceptions"][0].code, "MISSING_EVIDENCE")

    def test_auditor_cannot_approve_with_open_exceptions(self):
        self.db.add(models.ExceptionItem(organisation_id=self.org_id, revision_id=self.revision_id, calculation_run_id=self.run_id, code="MISSING_EVIDENCE", severity="high", description="Evidence missing"))
        self.db.commit()
        payload = schemas.AuditorReviewCreate(reviewer="auditor", decision="approved", comments="Reviewed", findings={})
        with self.assertRaises(Exception):
            auditor_service.create_review(self.db, self.run_id, payload)

    def test_auditor_can_record_conditional_decision(self):
        payload = schemas.AuditorReviewCreate(reviewer="auditor", decision="conditional", comments="Conditional acceptance subject to follow-up", findings={"follow_up":"obtain evidence"})
        result = auditor_service.create_review(self.db, self.run_id, payload)
        self.assertEqual(result["decision"], "conditional")
        self.assertEqual(result["run_status"], "auditor_conditional")

if __name__ == "__main__":
    unittest.main()
