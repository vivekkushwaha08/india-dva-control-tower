"""Deterministic analytical engine; not a scheme eligibility decision."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable

@dataclass(frozen=True)
class CostLine:
    amount: Decimal
    origin_status: str
    cost_component: str = "material"

@dataclass(frozen=True)
class CalculationResult:
    total_cost: Decimal
    declared_domestic_cost: Decimal
    declared_imported_cost: Decimal
    unknown_origin_cost: Decimal
    declared_domestic_cost_share_pct: Decimal | None
    qualification_status: str = "NOT_ASSESSED"

def calculate_declared_cost_share(lines: Iterable[CostLine]) -> CalculationResult:
    total = Decimal("0")
    domestic = Decimal("0")
    imported = Decimal("0")
    unknown = Decimal("0")
    for line in lines:
        if line.amount < 0:
            raise ValueError("Cost amounts cannot be negative")
        total += line.amount
        origin = line.origin_status.strip().lower()
        if origin == "domestic":
            domestic += line.amount
        elif origin == "imported":
            imported += line.amount
        else:
            unknown += line.amount
    share = (domestic / total * Decimal("100")) if total else None
    return CalculationResult(total, domestic, imported, unknown, share)
