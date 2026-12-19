from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from database import get_db
from auth.deps import get_current_head
from models.Explanatory import Explanatory, ExplanationStatus
from models.Head_of_department import Head_of_department
from schemas.AdminExplanationResponse import ExplanationCheckRequest

router = APIRouter(prefix="/admin/explanations", tags=["Admin Explanations"])

@router.patch(
    "/{explanatory_id}/check",
    summary="Проверить объяснительную",
    responses={
        200: {"description": "Решение принято"},
        400: {"description": "Объяснительная уже проверена или не отправлена студентом"},
        404: {"description": "Объяснительная не найдена"},
    }
)
def check_explanation(
    data: ExplanationCheckRequest,
    explanatory_id: int = Path(..., description="ID объяснительной", example=1),
    db: Session = Depends(get_db),
    current_head: Head_of_department = Depends(get_current_head)
):
    exp = db.query(Explanatory).filter(Explanatory.id == explanatory_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Объяснительная не найдена")
    if exp.status != ExplanationStatus.SUBMITTED:
        raise HTTPException(status_code=400, detail="Эту объяснительную уже проверили или она еще не отправлена студентом")

    if data.is_respect:
        exp.status = ExplanationStatus.ACCEPTED
        exp.is_respect = True
    else:
        exp.status = ExplanationStatus.REJECTED
        exp.is_respect = False

    db.commit()

    return {
        "message": "Решение принято",
        "explanatory_id": exp.id,
        "new_status": exp.status.value,
        "is_respect": exp.is_respect
    }
