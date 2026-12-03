from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from .config import settings
from .db import Base, engine, get_db
from . import models, schemas

app = FastAPI(title=settings.app_name, version="0.1.0", description="Evidence-led DVA workflow API. Outputs are analytical and do not determine scheme eligibility.")

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"status": "ok", "service": "dva-api"}

@app.post(f"{settings.api_prefix}/organisations", response_model=schemas.OrganisationRead, status_code=201)
def create_organisation(payload: schemas.OrganisationCreate, db: Session = Depends(get_db)):
    row = models.Organisation(**payload.model_dump()); db.add(row); db.commit(); db.refresh(row); return row

@app.get(f"{settings.api_prefix}/organisations", response_model=list[schemas.OrganisationRead])
def list_organisations(db: Session = Depends(get_db)):
    return db.query(models.Organisation).order_by(models.Organisation.id.desc()).all()

@app.post(f"{settings.api_prefix}/products", response_model=schemas.ProductRead, status_code=201)
def create_product(payload: schemas.ProductCreate, db: Session = Depends(get_db)):
    if not db.get(models.Organisation, payload.organisation_id): raise HTTPException(404, "Organisation not found")
    row = models.Product(**payload.model_dump()); db.add(row); db.commit(); db.refresh(row); return row

@app.get(f"{settings.api_prefix}/products", response_model=list[schemas.ProductRead])
def list_products(organisation_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(models.Product)
    if organisation_id: query = query.filter(models.Product.organisation_id == organisation_id)
    return query.order_by(models.Product.id.desc()).all()

@app.post(f"{settings.api_prefix}/suppliers", response_model=schemas.SupplierRead, status_code=201)
def create_supplier(payload: schemas.SupplierCreate, db: Session = Depends(get_db)):
    if not db.get(models.Organisation, payload.organisation_id): raise HTTPException(404, "Organisation not found")
    row = models.Supplier(**payload.model_dump()); db.add(row); db.commit(); db.refresh(row); return row

@app.get(f"{settings.api_prefix}/suppliers", response_model=list[schemas.SupplierRead])
def list_suppliers(organisation_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(models.Supplier)
    if organisation_id: query = query.filter(models.Supplier.organisation_id == organisation_id)
    return query.order_by(models.Supplier.id.desc()).all()

@app.post(f"{settings.api_prefix}/products/{'{'}product_id{'}'}/revisions", status_code=201)
def create_revision(product_id: int, payload: schemas.RevisionCreate, db: Session = Depends(get_db)):
    if not db.get(models.Product, product_id): raise HTTPException(404, "Product not found")
    revision = models.ProductRevision(product_id=product_id, revision=payload.revision); db.add(revision); db.flush()
    for item in payload.bom_items:
        if item.supplier_id and not db.get(models.Supplier, item.supplier_id):
            db.rollback(); raise HTTPException(404, f"Supplier {item.supplier_id} not found")
        db.add(models.BomItem(revision_id=revision.id, **item.model_dump()))
    db.commit(); db.refresh(revision)
    return {"id": revision.id, "product_id": product_id, "revision": revision.revision, "bom_items": len(payload.bom_items)}

@app.post(f"{settings.api_prefix}/rule-sets", status_code=201)
def create_rule_set(payload: schemas.RuleSetCreate, db: Session = Depends(get_db)):
    row = models.RuleSet(**payload.model_dump()); db.add(row); db.commit(); db.refresh(row)
    return {"id": row.id, "code": row.code, "version": row.version, "approved": row.approved}

@app.get(f"{settings.api_prefix}/rule-sets")
def list_rule_sets(db: Session = Depends(get_db)):
    return db.query(models.RuleSet).order_by(models.RuleSet.id.desc()).all()
