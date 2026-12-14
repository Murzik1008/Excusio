from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from auth.deps import get_current_student
from models.Explanatory import Explanatory, ExplanationStatus
from schemas.ExplanationDraftResponse import ExplanationDraftResponse

router = APIRouter(prefix="/student/explanations", tags=["Student Explanations"])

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
    
    mock_schedule = {
        101: {"discipline_name": "Математический анализ", "date": "2026-12-14T10:00:00"},
        102: {"discipline_name": "Физика", "date": "2026-12-14T12:00:00"},
        103: {"discipline_name": "Программирование", "date": "2026-12-14T14:00:00"},
    }
    
    result = []
    for draft in drafts:
        schedule_info = mock_schedule.get(draft.id_pari, {})
        result.append({
            "explanatory_id": draft.id,
            "id_pari": draft.id_pari,
            "discipline_name": schedule_info.get("discipline_name", "Неизвестно"),
            "absence_date": schedule_info.get("date", "Неизвестно"),
            "status": draft.status.value
        })
    
    return result
