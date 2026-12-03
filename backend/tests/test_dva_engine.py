import unittest
from decimal import Decimal
from app.dva_engine import CostLine, calculate_declared_cost_share

class DvaEngineTests(unittest.TestCase):
    def test_cost_share_and_unknown_are_separate(self):
        result = calculate_declared_cost_share([CostLine(Decimal("60"), "domestic"), CostLine(Decimal("30"), "imported"), CostLine(Decimal("10"), "unknown")])
        self.assertEqual(result.declared_domestic_cost_share_pct, Decimal("60.0"))
        self.assertEqual(result.unknown_origin_cost, Decimal("10"))
        self.assertEqual(result.qualification_status, "NOT_ASSESSED")
    def test_zero_total_has_no_percentage(self):
        result = calculate_declared_cost_share([CostLine(Decimal("0"), "domestic")])
        self.assertIsNone(result.declared_domestic_cost_share_pct)
    def test_negative_cost_rejected(self):
        with self.assertRaises(ValueError):
            calculate_declared_cost_share([CostLine(Decimal("-1"), "domestic")])

if __name__ == "__main__":
    unittest.main()
