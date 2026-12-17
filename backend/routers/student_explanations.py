from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import httpx

from database import get_db
from auth.deps import get_current_student
from models.Explanatory import Explanatory, ExplanationStatus
from schemas.ExplanationDraftResponse import ExplanationDraftResponse

router = APIRouter(prefix="/student/explanations", tags=["Student Explanations"])

EXTERNAL_SCHEDULE_URL = "https://15f4lggn-7079.eun1.devtunnels.ms/api/Schedule/{id}/info"


@router.get("/my-drafts", response_model=list[ExplanationDraftResponse])
def get_my_drafts(
    db: Session = Depends(get_db),
    current_student: dict = Depends(get_current_student)
):
    student_id = int(current_student["sub"])

    drafts = db.query(Explanatory).filter(
        Explanatory.id_student == student_id,
        Explanatory.status.in_([ExplanationStatus.DRAFT, ExplanationStatus.REJECTED])
    ).all()

    result = []
    for draft in drafts:
        discipline_name = "Неизвестно"
        absence_date = "Неизвестно"

        try:
            resp = httpx.get(
                EXTERNAL_SCHEDULE_URL.format(id=draft.id_pari),
                timeout=10.0
            )
            if resp.status_code == 200:
                data = resp.json()
                discipline_name = data.get("disciplineName", "Неизвестно")
                absence_date = data.get("date", "Неизвестно")
        except httpx.RequestError:
            pass

        result.append({
            "explanatory_id": draft.id,
            "id_pari": draft.id_pari,
            "discipline_name": discipline_name,
            "absence_date": absence_date,
            "status": draft.status.value
        })

    return result
