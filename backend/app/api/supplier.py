from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import get_db
from .. import schemas
from ..modules import supplier_service

router = APIRouter(prefix="/api/v1/supplier-portal", tags=["Supplier Portal"])

@router.get("/{supplier_id}/assignments")
def assignments(supplier_id: int, db: Session = Depends(get_db)):
    return supplier_service.list_assignments(db, supplier_id)

@router.get("/{supplier_id}/declarations")
def declarations(supplier_id: int, db: Session = Depends(get_db)):
    return supplier_service.list_declarations(db, supplier_id)

@router.post("/{supplier_id}/declarations", status_code=201)
def submit_declaration(supplier_id: int, payload: schemas.DeclarationCreate, db: Session = Depends(get_db)):
    return supplier_service.submit_declaration(db, supplier_id, payload)

@router.post("/{supplier_id}/evidence", status_code=201)
def register_evidence(supplier_id: int, payload: schemas.EvidenceCreate, db: Session = Depends(get_db)):
    return supplier_service.register_evidence(db, supplier_id, payload)
