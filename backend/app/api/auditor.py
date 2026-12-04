from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import get_db
from .. import schemas
from ..modules import auditor_service

router = APIRouter(prefix="/api/v1/auditor-portal", tags=["Auditor Portal"])

@router.get("/organisations/{organisation_id}/review-queue")
def review_queue(organisation_id: int, db: Session = Depends(get_db)):
    return auditor_service.review_queue(db, organisation_id)

@router.get("/calculation-runs/{run_id}")
def run_detail(run_id: int, db: Session = Depends(get_db)):
    return auditor_service.run_detail(db, run_id)

@router.post("/calculation-runs/{run_id}/reviews", status_code=201)
def create_review(run_id: int, payload: schemas.AuditorReviewCreate, db: Session = Depends(get_db)):
    return auditor_service.create_review(db, run_id, payload)
