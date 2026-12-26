import logging
import os
from fastapi import APIRouter, Depends, HTTPException, Path, BackgroundTasks
from sqlalchemy.orm import Session
import httpx
from config import use_mocks
from database import get_db
from auth.deps import get_current_head
from models.Explanatory import Explanatory, ExplanationStatus
from models.Head_of_department import HeadOfDepartment
from schemas.AdminExplanationResponse import ExplanationCheckRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin/explanations", tags=["Admin Explanations"])

EXTERNAL_EXCUSE_URL = "https://9qgkrmv3-7230.euw.devtunnels.ms/api/Attendance/excuse-status"


def _send_excuse_status(pari_id: int, student_id: int, status_value: int | None) -> None:
    if use_mocks():
        logger.info(
            "Мок: статус не отправляется в Attendance (pari=%s, student=%s, status=%s)",
            pari_id, student_id, status_value,
        )
        return

    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    api_key = os.getenv("EXTERNAL_API_KEY")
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
        logger.info(
            "Статус отправлен в Attendance: pari=%s student=%s status=%s -> %s",
            pari_id, student_id, status_value, resp.status_code,
        )
    except httpx.RequestError as e:
        logger.error(
            "Ошибка отправки статуса в Attendance (pari=%s, student=%s): %s",
            pari_id, student_id, e,
        )


@router.patch(
    "/{explanatory_id}/check",
    summary="Проверить объяснительную",
    description="Принимает решение: ACCEPTED/REJECTED, is_respect. Статус отправляется во внешнюю систему в фоне.",
    responses={
        200: {"description": "Решение принято"},
        400: {"description": "Объяснительная уже проверена или не отправлена"},
        404: {"description": "Объяснительная не найдена"},
    },
)
def check_explanation(
    data: ExplanationCheckRequest,
    background_tasks: BackgroundTasks,
    explanatory_id: int = Path(..., description="ID объяснительной", examples=[1]),
    db: Session = Depends(get_db),
    current_head: HeadOfDepartment = Depends(get_current_head),
):
    exp = db.query(Explanatory).filter(Explanatory.id == explanatory_id).first()
    if not exp:
        logger.warning("Объяснительная id=%s не найдена", explanatory_id)
        raise HTTPException(status_code=404, detail="Объяснительная не найдена")
    if exp.status != ExplanationStatus.SUBMITTED:
        logger.warning("Попытка проверить объяснительную id=%s в статусе %s", exp.id, exp.status.value)
        raise HTTPException(
            status_code=400,
            detail="Эту объяснительную уже проверили или она еще не отправлена студентом",
        )

    if data.is_respect:
        exp.status = ExplanationStatus.ACCEPTED
        exp.is_respect = True
        external_status = 1
    else:
        exp.status = ExplanationStatus.REJECTED
        exp.is_respect = False
        external_status = None

    db.commit()
    logger.info(
        "Зав %s принял решение по id=%s: %s (is_respect=%s)",
        current_head.login, exp.id, exp.status.value, exp.is_respect,
    )

    background_tasks.add_task(_send_excuse_status, exp.id_pari, exp.id_student, external_status)

    return {
        "message": "Решение принято",
        "explanatory_id": exp.id,
        "new_status": exp.status.value,
        "is_respect": exp.is_respect,
    }
