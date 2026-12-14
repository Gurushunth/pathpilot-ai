import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth import require_admin
from app.database import get_db
from app.models import AdmissionLead, User
from app.schemas import (
    AdmissionChatRequest,
    AdmissionChatResponse,
    AdmissionLeadCreate,
    AdmissionLeadOut,
)
from app.services.admission_service import admission_service

router = APIRouter(prefix="/api/admission", tags=["Admission Assistant"])


@router.get("/suggested")
def get_suggested_questions():
    return {"suggested_questions": admission_service.suggested_questions}


@router.post("/chat", response_model=AdmissionChatResponse)
def chat_admission(payload: AdmissionChatRequest):
    return admission_service.answer_question(payload.question)


@router.post("/apply", response_model=AdmissionLeadOut, status_code=201)
def submit_application_lead(payload: AdmissionLeadCreate, db: Session = Depends(get_db)):
    ref = f"SVC-2026-{uuid.uuid4().hex[:6].upper()}"
    lead = AdmissionLead(
        application_ref=ref,
        full_name=payload.full_name.strip(),
        email=payload.email.strip().lower(),
        phone=payload.phone.strip(),
        program_interest=payload.program_interest.strip(),
        qualification=payload.qualification.strip(),
        score_pct=payload.score_pct,
        notes=(payload.notes or "").strip() or None,
        status="Submitted",
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


@router.get("/leads", response_model=list[AdmissionLeadOut])
def list_leads(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return db.query(AdmissionLead).order_by(AdmissionLead.created_at.desc()).all()
