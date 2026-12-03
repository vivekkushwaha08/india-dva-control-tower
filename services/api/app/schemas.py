from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class OrganisationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    legal_name: str | None = None
    gstin: str | None = Field(default=None, min_length=15, max_length=15)

class OrganisationRead(OrganisationCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

class ProductCreate(BaseModel):
    organisation_id: int
    sku: str = Field(min_length=1, max_length=100)
    name: str
    category: str

class ProductRead(ProductCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

class SupplierCreate(BaseModel):
    organisation_id: int
    name: str
    country_code: str = Field(default="IN", min_length=2, max_length=2)
    gstin: str | None = None

class SupplierRead(SupplierCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

class BomItemInput(BaseModel):
    part_number: str
    description: str
    supplier_id: int | None = None
    quantity: float = Field(gt=0)
    unit_cost: float = Field(ge=0)
    origin_status: str = "unknown"
    cost_component: str = "material"

class RevisionCreate(BaseModel):
    revision: str
    bom_items: list[BomItemInput] = Field(default_factory=list)

class RuleSetCreate(BaseModel):
    code: str
    version: str
    scheme_name: str
    category: str
    effective_from: datetime
    effective_to: datetime | None = None
    source_reference: str
    methodology: dict
    approved: bool = False


class DeclarationCreate(BaseModel):
    supplier_id: int
    bom_item_id: int
    declaration_ref: str
    declared_origin: str = Field(pattern="^(domestic|imported|unknown)$")
    declared_value: float = Field(ge=0)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    valid_from: datetime
    valid_to: datetime | None = None
    evidence_id: int | None = None
    submitted_by: str = "supplier-portal"

class DeclarationReview(BaseModel):
    decision: str = Field(pattern="^(accepted|rejected|needs_clarification)$")
    reviewer: str
    note: str = Field(min_length=3)

class EvidenceCreate(BaseModel):
    organisation_id: int
    evidence_type: str
    title: str
    storage_key: str
    checksum_sha256: str | None = Field(default=None, min_length=64, max_length=64)

class CalculationRunCreate(BaseModel):
    revision_id: int
    rule_set_id: int
    performed_by: str = "system"

class AuditorReviewCreate(BaseModel):
    reviewer: str
    decision: str = Field(pattern="^(approved|rejected|conditional)$")
    comments: str = Field(min_length=3)
    findings: dict = Field(default_factory=dict)

class ExceptionResolve(BaseModel):
    resolution_note: str = Field(min_length=3)
    resolved_by: str

class RuleSetApproval(BaseModel):
    approver: str
    approval_note: str = Field(min_length=10)

class EvidenceReview(BaseModel):
    reviewer: str
    decision: str = Field(pattern="^(accepted|rejected)$")
    note: str = Field(min_length=3)
