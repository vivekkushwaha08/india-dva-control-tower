import unittest
from sqlalchemy.orm import configure_mappers
from app.db import Base
from app import models

class ModelMappingTests(unittest.TestCase):
    def test_all_workflow_tables_are_registered(self):
        configure_mappers()
        expected = {
            "organisations", "products", "product_revisions", "suppliers",
            "bom_items", "supplier_declarations", "evidence", "rule_sets",
            "calculation_runs", "exception_items", "auditor_reviews", "audit_events",
        }
        self.assertTrue(expected.issubset(set(Base.metadata.tables.keys())))

if __name__ == "__main__":
    unittest.main()
