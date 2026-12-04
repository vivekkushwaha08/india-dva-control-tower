from datetime import datetime, timezone
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import desc
from .config import settings
from .db import Base, engine, get_db
from . import models, schemas
from .api.supplier import router as supplier_portal_router
from .api.auditor import router as auditor_portal_router

app = FastAPI(
    title=settings.app_name,
    version="0.2.0",
    description="Evidence-led DVA workflow API. Analytical outputs do not determine scheme eligibility.",
)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(supplier_portal_router)
app.include_router(auditor_portal_router)

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"status": "ok", "service": "dva-api", "version": "0.2.0"}

def audit(db: Session, organisation_id: int | None, actor: str, action: str, entity_type: str, entity_id: int | str, details: dict | None = None):
    db.add(models.AuditEvent(
        organisation_id=organisation_id, actor=actor, action=action,
        entity_type=entity_type, entity_id=str(entity_id), details=details or {},
    ))

@app.post(f"{settings.api_prefix}/organisations", response_model=schemas.OrganisationRead, status_code=201)
def create_organisation(payload: schemas.OrganisationCreate, db: Session = Depends(get_db)):
    row = models.Organisation(**payload.model_dump())
    db.add(row); db.flush()
    audit(db, row.id, "system", "created", "organisation", row.id)
    db.commit(); db.refresh(row)
    return row

@app.get(f"{settings.api_prefix}/organisations", response_model=list[schemas.OrganisationRead])
def list_organisations(db: Session = Depends(get_db)):
    return db.query(models.Organisation).order_by(models.Organisation.id.desc()).all()

@app.post(f"{settings.api_prefix}/products", response_model=schemas.ProductRead, status_code=201)
def create_product(payload: schemas.ProductCreate, db: Session = Depends(get_db)):
    if not db.get(models.Organisation, payload.organisation_id):
        raise HTTPException(404, "Organisation not found")
    row = models.Product(**payload.model_dump()); db.add(row); db.flush()
    audit(db, row.organisation_id, "system", "created", "product", row.id)
    db.commit(); db.refresh(row)
    return row

@app.get(f"{settings.api_prefix}/products", response_model=list[schemas.ProductRead])
def list_products(organisation_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(models.Product)
    if organisation_id is not None:
        query = query.filter(models.Product.organisation_id == organisation_id)
    return query.order_by(models.Product.id.desc()).all()

@app.post(f"{settings.api_prefix}/suppliers", response_model=schemas.SupplierRead, status_code=201)
def create_supplier(payload: schemas.SupplierCreate, db: Session = Depends(get_db)):
    if not db.get(models.Organisation, payload.organisation_id):
        raise HTTPException(404, "Organisation not found")
    row = models.Supplier(**payload.model_dump()); db.add(row); db.flush()
    audit(db, row.organisation_id, "system", "created", "supplier", row.id)
    db.commit(); db.refresh(row)
    return row

@app.get(f"{settings.api_prefix}/suppliers", response_model=list[schemas.SupplierRead])
def list_suppliers(organisation_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(models.Supplier)
    if organisation_id is not None:
        query = query.filter(models.Supplier.organisation_id == organisation_id)
    return query.order_by(models.Supplier.id.desc()).all()

@app.post(f"{settings.api_prefix}/products/{{product_id}}/revisions", status_code=201)
def create_revision(product_id: int, payload: schemas.RevisionCreate, db: Session = Depends(get_db)):
    product = db.get(models.Product, product_id)
    if not product:
        raise HTTPException(404, "Product not found")
    if db.query(models.ProductRevision).filter_by(product_id=product_id, revision=payload.revision).first():
        raise HTTPException(409, "Revision identifier already exists for this product")
    revision = models.ProductRevision(product_id=product_id, revision=payload.revision)
    db.add(revision); db.flush()
    for item in payload.bom_items:
        if item.supplier_id:
            supplier = db.get(models.Supplier, item.supplier_id)
            if not supplier or supplier.organisation_id != product.organisation_id:
                db.rollback()
                raise HTTPException(400, "BOM supplier must belong to the product organisation")
        db.add(models.BomItem(revision_id=revision.id, **item.model_dump()))
    audit(db, product.organisation_id, "system", "created", "product_revision", revision.id, {"revision": payload.revision, "bom_lines": len(payload.bom_items)})
    db.commit(); db.refresh(revision)
    return {"id": revision.id, "product_id": product_id, "revision": revision.revision, "bom_items": len(payload.bom_items)}

@app.get(f"{settings.api_prefix}/products/{{product_id}}/revisions")
def list_revisions(product_id: int, db: Session = Depends(get_db)):
    if not db.get(models.Product, product_id):
        raise HTTPException(404, "Product not found")
    revisions = db.query(models.ProductRevision).filter_by(product_id=product_id).order_by(models.ProductRevision.id.desc()).all()
    return [{"id": r.id, "revision": r.revision, "status": r.status, "bom_items": [{"id": b.id, "part_number": b.part_number, "description": b.description, "supplier_id": b.supplier_id, "quantity": str(b.quantity), "unit_cost": str(b.unit_cost), "origin_status": b.origin_status, "cost_component": b.cost_component} for b in r.bom_items]} for r in revisions]

@app.post(f"{settings.api_prefix}/evidence", status_code=201)
def create_evidence(payload: schemas.EvidenceCreate, db: Session = Depends(get_db)):
    if not db.get(models.Organisation, payload.organisation_id):
        raise HTTPException(404, "Organisation not found")
    row = models.Evidence(**payload.model_dump())
    db.add(row); db.flush()
    audit(db, row.organisation_id, "system", "registered", "evidence", row.id, {"evidence_type": row.evidence_type, "checksum_sha256": row.checksum_sha256})
    db.commit(); db.refresh(row)
    return {"id": row.id, "status": row.status, "title": row.title, "storage_key": row.storage_key}

@app.post(f"{settings.api_prefix}/evidence/{{evidence_id}}/review")
def review_evidence(evidence_id: int, payload: schemas.EvidenceReview, db: Session = Depends(get_db)):
    row = db.get(models.Evidence, evidence_id)
    if not row:
        raise HTTPException(404, "Evidence not found")
    if row.status != "submitted":
        raise HTTPException(409, "Only submitted evidence can be reviewed")
    row.status = payload.decision
    row.reviewed_by = payload.reviewer
    row.review_note = payload.note
    row.reviewed_at = datetime.now(timezone.utc)
    audit(db, row.organisation_id, payload.reviewer, "reviewed", "evidence", row.id, {"decision": payload.decision, "note": payload.note})
    db.commit()
    return {"id": row.id, "status": row.status, "reviewed_by": row.reviewed_by}

@app.get(f"{settings.api_prefix}/evidence")
def list_evidence(organisation_id: int, db: Session = Depends(get_db)):
    return db.query(models.Evidence).filter_by(organisation_id=organisation_id).order_by(models.Evidence.id.desc()).all()

@app.post(f"{settings.api_prefix}/declarations", status_code=201)
def submit_declaration(payload: schemas.DeclarationCreate, db: Session = Depends(get_db)):
    supplier = db.get(models.Supplier, payload.supplier_id)
    bom = db.get(models.BomItem, payload.bom_item_id)
    if not supplier or not bom:
        raise HTTPException(404, "Supplier or BOM item not found")
    revision = db.get(models.ProductRevision, bom.revision_id)
    product = db.get(models.Product, revision.product_id)
    if supplier.organisation_id != product.organisation_id:
        raise HTTPException(400, "Supplier and product must belong to the same organisation")
    if bom.supplier_id != supplier.id:
        raise HTTPException(400, "Declaration supplier must match the supplier assigned to this BOM line")
    if payload.valid_to and payload.valid_to < payload.valid_from:
        raise HTTPException(400, "valid_to must be on or after valid_from")
    if payload.evidence_id:
        evidence = db.get(models.Evidence, payload.evidence_id)
        if not evidence or evidence.organisation_id != product.organisation_id:
            raise HTTPException(400, "Evidence must exist within the product organisation")
    row = models.SupplierDeclaration(**payload.model_dump())
    db.add(row); db.flush()
    audit(db, product.organisation_id, payload.submitted_by, "submitted", "supplier_declaration", row.id, {"bom_item_id": bom.id, "origin": row.declared_origin})
    db.commit(); db.refresh(row)
    return {"id": row.id, "status": row.status, "declaration_ref": row.declaration_ref}

@app.get(f"{settings.api_prefix}/declarations")
def list_declarations(organisation_id: int, status: str | None = None, db: Session = Depends(get_db)):
    query = db.query(models.SupplierDeclaration).join(models.Supplier).filter(models.Supplier.organisation_id == organisation_id)
    if status:
        query = query.filter(models.SupplierDeclaration.status == status)
    return query.order_by(models.SupplierDeclaration.id.desc()).all()

@app.post(f"{settings.api_prefix}/declarations/{{declaration_id}}/review")
def review_declaration(declaration_id: int, payload: schemas.DeclarationReview, db: Session = Depends(get_db)):
    row = db.get(models.SupplierDeclaration, declaration_id)
    if not row:
        raise HTTPException(404, "Declaration not found")
    supplier = db.get(models.Supplier, row.supplier_id)
    if row.status != "submitted":
        raise HTTPException(409, "Only submitted declarations can be reviewed")
    row.status = payload.decision
    row.reviewed_by = payload.reviewer
    row.review_note = payload.note
    audit(db, supplier.organisation_id, payload.reviewer, "reviewed", "supplier_declaration", row.id, {"decision": payload.decision, "note": payload.note})
    db.commit()
    return {"id": row.id, "status": row.status}

@app.post(f"{settings.api_prefix}/rule-sets", status_code=201)
def create_rule_set(payload: schemas.RuleSetCreate, db: Session = Depends(get_db)):
    if payload.effective_to and payload.effective_to < payload.effective_from:
        raise HTTPException(400, "effective_to must be on or after effective_from")
    if db.query(models.RuleSet).filter_by(code=payload.code).first():
        raise HTTPException(409, "Rule-set code already exists; publish a new code/version identifier")
    rule_data = payload.model_dump()
    rule_data["approved"] = False
    row = models.RuleSet(**rule_data)
    db.add(row); db.flush()
    audit(db, None, "system", "created", "rule_set", row.id, {"code": row.code, "version": row.version})
    db.commit(); db.refresh(row)
    return {"id": row.id, "code": row.code, "version": row.version, "approved": row.approved}

@app.post(f"{settings.api_prefix}/rule-sets/{{rule_set_id}}/approve")
def approve_rule_set(rule_set_id: int, payload: schemas.RuleSetApproval, db: Session = Depends(get_db)):
    row = db.get(models.RuleSet, rule_set_id)
    if not row:
        raise HTTPException(404, "Rule set not found")
    if row.approved:
        raise HTTPException(409, "Rule set is already approved; publish a new version for changes")
    row.approved = True
    row.approved_by = payload.approver
    row.approval_note = payload.approval_note
    row.approved_at = datetime.now(timezone.utc)
    audit(db, None, payload.approver, "approved", "rule_set", row.id, {"approval_note": payload.approval_note, "source_reference": row.source_reference})
    db.commit()
    return {"id": row.id, "approved": row.approved, "approved_by": row.approved_by, "approved_at": row.approved_at}

@app.get(f"{settings.api_prefix}/rule-sets")
def list_rule_sets(db: Session = Depends(get_db)):
    return db.query(models.RuleSet).order_by(models.RuleSet.id.desc()).all()

@app.post(f"{settings.api_prefix}/calculation-runs", status_code=201)
def create_calculation_run(payload: schemas.CalculationRunCreate, db: Session = Depends(get_db)):
    revision = db.get(models.ProductRevision, payload.revision_id)
    rule = db.get(models.RuleSet, payload.rule_set_id)
    if not revision or not rule:
        raise HTTPException(404, "Product revision or rule set not found")
    product = db.get(models.Product, revision.product_id)
    if product.category.casefold() != rule.category.casefold():
        raise HTTPException(400, "Rule-set category does not match product category")
    now = datetime.now(timezone.utc)
    effective_from = rule.effective_from
    effective_to = rule.effective_to
    if effective_from.tzinfo is None:
        effective_from = effective_from.replace(tzinfo=timezone.utc)
    if effective_to and effective_to.tzinfo is None:
        effective_to = effective_to.replace(tzinfo=timezone.utc)
    if not rule.approved:
        raise HTTPException(409, "Rule set must be approved before calculation")
    if now < effective_from or (effective_to and now > effective_to):
        raise HTTPException(400, "Rule set is not effective at the current time")
    if not rule.source_reference.strip() or not rule.methodology:
        raise HTTPException(400, "Rule set requires source reference and methodology")
    bom_items = db.query(models.BomItem).filter_by(revision_id=revision.id).all()
    if not bom_items:
        raise HTTPException(400, "Product revision has no BOM lines")
    input_lines = []
    exceptions = []
    from decimal import Decimal as D
    total = D("0"); domestic = D("0"); imported = D("0"); unknown = D("0")
    accepted_by_bom = {}
    declarations = db.query(models.SupplierDeclaration).join(models.BomItem, models.SupplierDeclaration.bom_item_id == models.BomItem.id).filter(models.BomItem.revision_id == revision.id, models.SupplierDeclaration.status == "accepted").order_by(desc(models.SupplierDeclaration.id)).all()
    for declaration in declarations:
        valid_from = declaration.valid_from
        valid_to = declaration.valid_to
        if valid_from.tzinfo is None:
            valid_from = valid_from.replace(tzinfo=timezone.utc)
        if valid_to and valid_to.tzinfo is None:
            valid_to = valid_to.replace(tzinfo=timezone.utc)
        if valid_from <= now and (valid_to is None or valid_to >= now):
            accepted_by_bom.setdefault(declaration.bom_item_id, declaration)
    for item in bom_items:
        amount = D(str(item.quantity)) * D(str(item.unit_cost))
        declaration = accepted_by_bom.get(item.id)
        origin = declaration.declared_origin if declaration else "unknown"
        evidence_id = declaration.evidence_id if declaration else None
        evidence_row = db.get(models.Evidence, evidence_id) if evidence_id else None
        evidence_valid = bool(evidence_row and evidence_row.status == "accepted")
        if not declaration:
            exceptions.append(("MISSING_ACCEPTED_DECLARATION", "high", f"No accepted supplier declaration for BOM line {item.part_number}."))
        elif not evidence_valid:
            exceptions.append(("MISSING_OR_UNVERIFIED_EVIDENCE", "high", f"Accepted declaration {declaration.declaration_ref} has no accepted evidence record."))
        if origin == "domestic":
            domestic += amount
        elif origin == "imported":
            imported += amount
        else:
            unknown += amount
            if declaration:
                exceptions.append(("UNKNOWN_ORIGIN", "high", f"BOM line {item.part_number} has unknown declared origin."))
        total += amount
        input_lines.append({"bom_item_id": item.id, "part_number": item.part_number, "supplier_id": item.supplier_id, "quantity": str(item.quantity), "unit_cost": str(item.unit_cost), "extended_cost": str(amount), "cost_component": item.cost_component, "origin": origin, "declaration_id": declaration.id if declaration else None, "declaration_status": declaration.status if declaration else None, "declaration_valid_from": declaration.valid_from.isoformat() if declaration else None, "declaration_valid_to": declaration.valid_to.isoformat() if declaration and declaration.valid_to else None, "declaration_reviewed_by": declaration.reviewed_by if declaration else None, "declared_value": str(declaration.declared_value) if declaration else None, "declaration_currency": declaration.currency if declaration else None, "evidence_id": evidence_id, "evidence_status": evidence_row.status if evidence_row else None, "evidence_checksum_sha256": evidence_row.checksum_sha256 if evidence_row else None})
    share = (domestic / total * D("100")) if total else None
    output = {"total_cost": str(total), "declared_domestic_cost": str(domestic), "declared_imported_cost": str(imported), "unknown_origin_cost": str(unknown), "declared_domestic_cost_share_pct": str(share) if share is not None else None, "qualification_status": "NOT_ASSESSED", "exceptions_count": len(exceptions)}
    snapshot = {"revision_id": revision.id, "product_id": product.id, "product_category": product.category, "rule_set_id": rule.id, "rule_set_code": rule.code, "rule_set_version": rule.version, "rule_source_reference": rule.source_reference, "rule_effective_from": rule.effective_from.isoformat(), "rule_effective_to": rule.effective_to.isoformat() if rule.effective_to else None, "rule_approved_by": rule.approved_by, "rule_approved_at": rule.approved_at.isoformat() if rule.approved_at else None, "methodology": rule.methodology, "engine_version": "0.2.0", "lines": input_lines}
    run = models.CalculationRun(revision_id=revision.id, rule_set_id=rule.id, status="pending_auditor_review", input_snapshot=snapshot, output_snapshot=output)
    db.add(run); db.flush()
    for code, severity, description in exceptions:
        db.add(models.ExceptionItem(organisation_id=product.organisation_id, revision_id=revision.id, calculation_run_id=run.id, code=code, severity=severity, description=description))
    audit(db, product.organisation_id, payload.performed_by, "calculated", "calculation_run", run.id, {"rule_set_id": rule.id, "qualification_status": "NOT_ASSESSED", "exceptions": len(exceptions)})
    db.commit(); db.refresh(run)
    return {"id": run.id, "status": run.status, "input_snapshot": run.input_snapshot, "output_snapshot": run.output_snapshot, "exceptions": [{"code": c, "severity": s, "description": d} for c, s, d in exceptions]}

@app.get(f"{settings.api_prefix}/calculation-runs")
def list_calculation_runs(organisation_id: int, db: Session = Depends(get_db)):
    return db.query(models.CalculationRun).join(models.ProductRevision).join(models.Product).filter(models.Product.organisation_id == organisation_id).order_by(models.CalculationRun.id.desc()).all()

@app.get(f"{settings.api_prefix}/calculation-runs/{{run_id}}")
def get_calculation_run(run_id: int, db: Session = Depends(get_db)):
    row = db.get(models.CalculationRun, run_id)
    if not row:
        raise HTTPException(404, "Calculation run not found")
    return {"id": row.id, "status": row.status, "input_snapshot": row.input_snapshot, "output_snapshot": row.output_snapshot, "created_at": row.created_at}

@app.get(f"{settings.api_prefix}/exceptions")
def list_exceptions(organisation_id: int, status: str | None = "open", db: Session = Depends(get_db)):
    query = db.query(models.ExceptionItem).filter_by(organisation_id=organisation_id)
    if status:
        query = query.filter(models.ExceptionItem.status == status)
    return query.order_by(models.ExceptionItem.id.desc()).all()

@app.post(f"{settings.api_prefix}/exceptions/{{exception_id}}/resolve")
def resolve_exception(exception_id: int, payload: schemas.ExceptionResolve, db: Session = Depends(get_db)):
    row = db.get(models.ExceptionItem, exception_id)
    if not row:
        raise HTTPException(404, "Exception not found")
    if row.status == "resolved":
        raise HTTPException(409, "Exception is already resolved")
    row.status = "resolved"; row.resolution_note = payload.resolution_note
    audit(db, row.organisation_id, payload.resolved_by, "resolved", "exception", row.id, {"note": payload.resolution_note})
    db.commit()
    return {"id": row.id, "status": row.status}

@app.post(f"{settings.api_prefix}/calculation-runs/{{run_id}}/reviews", status_code=201)
def create_auditor_review(run_id: int, payload: schemas.AuditorReviewCreate, db: Session = Depends(get_db)):
    run = db.get(models.CalculationRun, run_id)
    if not run:
        raise HTTPException(404, "Calculation run not found")
    product = db.get(models.Product, db.get(models.ProductRevision, run.revision_id).product_id)
    if db.query(models.AuditorReview).filter_by(calculation_run_id=run_id).first():
        raise HTTPException(409, "This calculation run already has an auditor decision; create a new run for re-review")
    open_exceptions = db.query(models.ExceptionItem).filter_by(calculation_run_id=run_id, status="open").count()
    if payload.decision == "approved" and open_exceptions:
        raise HTTPException(409, f"Cannot approve while {open_exceptions} exception(s) remain open; resolve them or issue a conditional decision")
    review = models.AuditorReview(calculation_run_id=run_id, reviewer=payload.reviewer, decision=payload.decision, comments=payload.comments, findings=payload.findings)
    run.status = {"approved": "auditor_approved", "rejected": "auditor_rejected", "conditional": "auditor_conditional"}[payload.decision]
    db.add(review)
    audit(db, product.organisation_id, payload.reviewer, "auditor_reviewed", "calculation_run", run.id, {"decision": payload.decision, "comments": payload.comments})
    db.commit(); db.refresh(review)
    return {"id": review.id, "calculation_run_id": run_id, "decision": review.decision, "run_status": run.status}

@app.get(f"{settings.api_prefix}/calculation-runs/{{run_id}}/reviews")
def list_auditor_reviews(run_id: int, db: Session = Depends(get_db)):
    return db.query(models.AuditorReview).filter_by(calculation_run_id=run_id).order_by(models.AuditorReview.id.desc()).all()

@app.get(f"{settings.api_prefix}/audit-events")
def list_audit_events(organisation_id: int, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.AuditEvent).filter(models.AuditEvent.organisation_id == organisation_id).order_by(models.AuditEvent.id.desc()).limit(min(max(limit, 1), 500)).all()
