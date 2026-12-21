import os
from fastapi import APIRouter, Depends, HTTPException, Path, BackgroundTasks
from sqlalchemy.orm import Session
import httpx

from database import get_db
from auth.deps import get_current_head
from models.Explanatory import Explanatory, ExplanationStatus
from models.Head_of_department import Head_of_department
from schemas.AdminExplanationResponse import ExplanationCheckRequest

router = APIRouter(prefix="/admin/explanations", tags=["Admin Explanations"])

EXTERNAL_EXCUSE_URL = "https://9qgkrmv3-7230.euw.devtunnels.ms/api/Attendance/excuse-status"


def _send_excuse_status(pari_id: int, student_id: int, status_value: int | None) -> None:
    api_key = os.getenv("EXTERNAL_API_KEY")
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["X-Api-Key"] = api_key

    try:
        resp = httpx.patch(
            EXTERNAL_EXCUSE_URL,
            json={
                "idLesson": pari_id,
                "idStudent": student_id,
                "excuseStatus": status_value,
            },
            headers=headers,
            timeout=10.0,
        )
        print(f"[excuse-status] pari={pari_id} student={student_id} status={status_value} -> {resp.status_code}")
    except httpx.RequestError as e:
        print(f"[excuse-status] ERROR: {e}")


@router.patch(
    "/{explanatory_id}/check",
    summary="Проверить объяснительную",
    description="Принимает решение по объяснительной: принять (ACCEPTED) или отправить на переписывание (REJECTED). Флаг is_respect влияет только при принятии. Статус отправляется во внешнюю систему в фоне.",
    responses={
        200: {"description": "Решение принято"},
        400: {"description": "Объяснительная уже проверена или не отправлена студентом"},
        404: {"description": "Объяснительная не найдена"},
    }
)
def check_explanation(
    data: ExplanationCheckRequest,
    background_tasks: BackgroundTasks,
    explanatory_id: int = Path(..., description="ID объяснительной", example=1),
    db: Session = Depends(get_db),
    current_head: Head_of_department = Depends(get_current_head),
):
    exp = db.query(Explanatory).filter(Explanatory.id == explanatory_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Объяснительная не найдена")
    if exp.status != ExplanationStatus.SUBMITTED:
        raise HTTPException(status_code=400, detail="Эту объяснительную уже проверили или она еще не отправлена студентом")

    if data.is_respect:
        exp.status = ExplanationStatus.ACCEPTED
        exp.is_respect = True
        external_status = 1
    else:
        exp.status = ExplanationStatus.REJECTED
        exp.is_respect = False
        external_status = None

    db.commit()

    # Отправляем статус в фоне — ответ пользователю не ждёт внешнюю систему
    background_tasks.add_task(_send_excuse_status, exp.id_pari, exp.id_student, external_status)

    return {
        "message": "Решение принято",
        "explanatory_id": exp.id,
        "new_status": exp.status.value,
        "is_respect": exp.is_respect,
    }
