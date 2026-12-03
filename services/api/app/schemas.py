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
    bom_items: list[BomItemInput] = []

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
