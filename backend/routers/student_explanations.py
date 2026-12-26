import logging
import httpx
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from config import use_mocks
from mocks import MOCK_SCHEDULE
from database import get_db
from auth.deps import get_current_student
from models.Explanatory import Explanatory, ExplanationStatus
from schemas.ExplanationDraftResponse import ExplanationDraftResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/student/explanations", tags=["Student Explanations"])

EXTERNAL_SCHEDULE_URL = "https://wlwm1j9s-7079.euw.devtunnels.ms/api/Schedule/{id}/info"


@router.get(
    "/my-drafts",
    response_model=list[ExplanationDraftResponse],
    summary="Получение своих объяснительных (для студента)",
)
def get_my_drafts(
    db: Session = Depends(get_db),
    current_student: dict = Depends(get_current_student),
):
    student_id = int(current_student["sub"])
    logger.info("Студент %s запросил свои объяснительные", student_id)

    drafts = db.query(Explanatory).filter(
        Explanatory.id_student == student_id,
        Explanatory.status.in_([ExplanationStatus.DRAFT, ExplanationStatus.REJECTED]),
    ).all()
    logger.info("Студент %s: найдено черновиков/отклонённых: %d", student_id, len(drafts))

    result = []
    for draft in drafts:
        discipline_name = "Неизвестно"
        absence_date = "Неизвестно"

        if use_mocks():
            mock = MOCK_SCHEDULE.get(draft.id_pari, {})
            discipline_name = mock.get("disciplineName", "Неизвестно")
            absence_date = mock.get("date", "Неизвестно")
        else:
            try:
                resp = httpx.get(
                    EXTERNAL_SCHEDULE_URL.format(id=draft.id_pari),
                    timeout=10.0,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    discipline_name = data.get("disciplineName", "Неизвестно")
                    absence_date = data.get("date", "Неизвестно")
                else:
                    logger.warning("Schedule вернул %s для id_pari=%s", resp.status_code, draft.id_pari)
            except httpx.RequestError as e:
                logger.error("Ошибка запроса к Schedule (id_pari=%s): %s", draft.id_pari, e)

        result.append({
            "explanatory_id": draft.id,
            "id_pari": draft.id_pari,
            "discipline_name": discipline_name,
            "absence_date": absence_date,
            "status": draft.status.value,
        })

    logger.info("Возвращено записей: %d", len(result))
    return result
