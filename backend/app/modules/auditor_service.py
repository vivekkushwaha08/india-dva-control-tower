from fastapi import HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas

def review_queue(db: Session, organisation_id: int):
    runs = (
        db.query(models.CalculationRun, models.ProductRevision, models.Product)
        .join(models.ProductRevision, models.CalculationRun.revision_id == models.ProductRevision.id)
        .join(models.Product, models.ProductRevision.product_id == models.Product.id)
        .filter(models.Product.organisation_id == organisation_id)
        .order_by(models.CalculationRun.id.desc()).all()
    )
    result = []
    for run, revision, product in runs:
        open_count = db.query(models.ExceptionItem).filter_by(calculation_run_id=run.id, status="open").count()
        review = db.query(models.AuditorReview).filter_by(calculation_run_id=run.id).order_by(models.AuditorReview.id.desc()).first()
        result.append({
            "run_id": run.id, "run_status": run.status, "created_at": run.created_at,
            "product_id": product.id, "product_name": product.name, "sku": product.sku,
            "revision_id": revision.id, "revision": revision.revision,
            "category": product.category, "open_exceptions": open_count,
            "decision": review.decision if review else None, "reviewer": review.reviewer if review else None,
            "output_snapshot": run.output_snapshot,
        })
    return result

def run_detail(db: Session, run_id: int):
    run = db.get(models.CalculationRun, run_id)
    if not run:
        raise HTTPException(404, "Calculation run not found")
    revision = db.get(models.ProductRevision, run.revision_id)
    product = db.get(models.Product, revision.product_id)
    exceptions = db.query(models.ExceptionItem).filter_by(calculation_run_id=run_id).order_by(models.ExceptionItem.id.asc()).all()
    reviews = db.query(models.AuditorReview).filter_by(calculation_run_id=run_id).order_by(models.AuditorReview.id.desc()).all()
    return {
        "id": run.id, "status": run.status, "created_at": run.created_at,
        "product": {"id": product.id, "name": product.name, "sku": product.sku, "category": product.category},
        "revision": {"id": revision.id, "revision": revision.revision},
        "input_snapshot": run.input_snapshot, "output_snapshot": run.output_snapshot,
        "exceptions": exceptions, "reviews": reviews,
    }

def create_review(db: Session, run_id: int, payload: schemas.AuditorReviewCreate):
    run = db.get(models.CalculationRun, run_id)
    if not run:
        raise HTTPException(404, "Calculation run not found")
    revision = db.get(models.ProductRevision, run.revision_id)
    product = db.get(models.Product, revision.product_id)
    if db.query(models.AuditorReview).filter_by(calculation_run_id=run_id).first():
        raise HTTPException(409, "This calculation run already has an auditor decision")
    open_exceptions = db.query(models.ExceptionItem).filter_by(calculation_run_id=run_id, status="open").count()
    if payload.decision == "approved" and open_exceptions:
        raise HTTPException(409, f"Cannot approve while {open_exceptions} exception(s) remain open")
    review = models.AuditorReview(
        calculation_run_id=run_id, reviewer=payload.reviewer, decision=payload.decision,
        comments=payload.comments, findings=payload.findings,
    )
    run.status = {"approved": "auditor_approved", "rejected": "auditor_rejected", "conditional": "auditor_conditional"}[payload.decision]
    db.add(review)
    db.add(models.AuditEvent(
        organisation_id=product.organisation_id, actor=payload.reviewer, action="auditor_reviewed",
        entity_type="calculation_run", entity_id=str(run.id),
        details={"decision": payload.decision, "comments": payload.comments},
    ))
    db.commit()
    db.refresh(review)
    return {"id": review.id, "calculation_run_id": run_id, "decision": review.decision, "run_status": run.status}
