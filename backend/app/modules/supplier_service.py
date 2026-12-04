from datetime import datetime, timezone
from fastapi import HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas

def get_supplier_or_404(db: Session, supplier_id: int) -> models.Supplier:
    supplier = db.get(models.Supplier, supplier_id)
    if not supplier:
        raise HTTPException(404, "Supplier not found")
    return supplier

def list_assignments(db: Session, supplier_id: int):
    supplier = get_supplier_or_404(db, supplier_id)
    rows = (
        db.query(models.BomItem, models.ProductRevision, models.Product)
        .join(models.ProductRevision, models.BomItem.revision_id == models.ProductRevision.id)
        .join(models.Product, models.ProductRevision.product_id == models.Product.id)
        .filter(models.BomItem.supplier_id == supplier.id)
        .order_by(models.Product.id.desc(), models.ProductRevision.id.desc(), models.BomItem.id.desc())
        .all()
    )
    return [{
        "bom_item_id": bom.id, "part_number": bom.part_number, "description": bom.description,
        "quantity": str(bom.quantity), "unit_cost": str(bom.unit_cost), "cost_component": bom.cost_component,
        "product_id": product.id, "product_name": product.name, "sku": product.sku, "category": product.category,
        "revision_id": revision.id, "revision": revision.revision, "organisation_id": supplier.organisation_id,
        "supplier_id": supplier.id,
    } for bom, revision, product in rows]

def list_declarations(db: Session, supplier_id: int):
    get_supplier_or_404(db, supplier_id)
    return db.query(models.SupplierDeclaration).filter_by(supplier_id=supplier_id).order_by(models.SupplierDeclaration.id.desc()).all()

def submit_declaration(db: Session, supplier_id: int, payload: schemas.DeclarationCreate):
    supplier = get_supplier_or_404(db, supplier_id)
    if payload.supplier_id != supplier.id:
        raise HTTPException(400, "Payload supplier_id must match the authenticated supplier context")
    bom = db.get(models.BomItem, payload.bom_item_id)
    if not bom:
        raise HTTPException(404, "Assigned BOM line not found")
    revision = db.get(models.ProductRevision, bom.revision_id)
    product = db.get(models.Product, revision.product_id)
    if bom.supplier_id != supplier.id or product.organisation_id != supplier.organisation_id:
        raise HTTPException(403, "BOM line is not assigned to this supplier")
    if payload.valid_to and payload.valid_to < payload.valid_from:
        raise HTTPException(400, "valid_to must be on or after valid_from")
    if payload.evidence_id:
        evidence = db.get(models.Evidence, payload.evidence_id)
        if not evidence or evidence.organisation_id != supplier.organisation_id:
            raise HTTPException(400, "Evidence must belong to the manufacturer organisation")
    row = models.SupplierDeclaration(**payload.model_dump())
    db.add(row)
    db.flush()
    db.add(models.AuditEvent(
        organisation_id=supplier.organisation_id, actor=payload.submitted_by, action="submitted",
        entity_type="supplier_declaration", entity_id=str(row.id),
        details={"supplier_id": supplier.id, "bom_item_id": bom.id, "declared_origin": row.declared_origin},
    ))
    db.commit()
    db.refresh(row)
    return {"id": row.id, "status": row.status, "declaration_ref": row.declaration_ref}

def register_evidence(db: Session, supplier_id: int, payload: schemas.EvidenceCreate):
    supplier = get_supplier_or_404(db, supplier_id)
    if payload.organisation_id != supplier.organisation_id:
        raise HTTPException(403, "Evidence must be registered under the supplier's manufacturer organisation")
    row = models.Evidence(**payload.model_dump())
    db.add(row)
    db.flush()
    db.add(models.AuditEvent(
        organisation_id=supplier.organisation_id, actor=f"supplier:{supplier.id}", action="registered",
        entity_type="evidence", entity_id=str(row.id),
        details={"evidence_type": row.evidence_type, "supplier_id": supplier.id},
    ))
    db.commit()
    db.refresh(row)
    return {"id": row.id, "status": row.status, "title": row.title}
