import logging
import os
from collections import defaultdict
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import httpx
from config import use_mocks
from mocks import MOCK_STUDENTS, MOCK_SCHEDULE
from database import get_db
from auth.deps import get_current_head
from models.Explanatory import Explanatory, ExplanationStatus
from models.Head_of_department import HeadOfDepartment
from schemas.AdminExplanationResponse import ExplanationForAdmin, GroupedExplanations

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin/explanations", tags=["Admin Explanations"])

# Базовый URL системы студентов (совпадает с student_auth.py)
EXTERNAL_STUDENTS_BASE = "https://fv4pvk8g-5080.euw.devtunnels.ms"
EXTERNAL_STUDENT_GROUP_URL = f"{EXTERNAL_STUDENTS_BASE}/api/Students/{{id}}/group"
EXTERNAL_STUDENT_FULLNAME_URL = f"{EXTERNAL_STUDENTS_BASE}/api/Students/{{id}}/full-name"

EXTERNAL_SCHEDULE_URL = "https://wlwm1j9s-7079.euw.devtunnels.ms/api/Schedule/{id}/info"


def _external_headers() -> dict[str, str]:
    headers = {"Accept": "application/json"}
    api_key = os.getenv("EXTERNAL_API_KEY")
    if api_key:
        headers["X-Api-Key"] = api_key
    return headers


def _get_student_group(student_id: int) -> str:
    try:
        resp = httpx.get(
            EXTERNAL_STUDENT_GROUP_URL.format(id=student_id),
            headers=_external_headers(),
            timeout=10.0,
        )
        if resp.status_code == 200:
            return resp.json().get("groupName", "Без группы")
        logger.warning("Students/group вернул %s для student=%s", resp.status_code, student_id)
    except httpx.RequestError as e:
        logger.error("Ошибка запроса к Students/group (student=%s): %s", student_id, e)
    return "Без группы"


def _get_student_full_name(student_id: int) -> str:
    try:
        resp = httpx.get(
            EXTERNAL_STUDENT_FULLNAME_URL.format(id=student_id),
            headers=_external_headers(),
            timeout=10.0,
        )
        if resp.status_code == 200:
            return resp.json().get("fullName", "Неизвестно")
        logger.warning("Students/full-name вернул %s для student=%s", resp.status_code, student_id)
    except httpx.RequestError as e:
        logger.error("Ошибка запроса к Students/full-name (student=%s): %s", student_id, e)
    return "Неизвестно"


def _get_schedule_info(pari_id: int) -> tuple[str, str]:
    try:
        resp = httpx.get(
            EXTERNAL_SCHEDULE_URL.format(id=pari_id),
            timeout=10.0,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data.get("disciplineName", "Неизвестно"), data.get("date", "Неизвестно")
        logger.warning("Schedule вернул %s для id_pari=%s", resp.status_code, pari_id)
    except httpx.RequestError as e:
        logger.error("Ошибка запроса к Schedule (id_pari=%s): %s", pari_id, e)
    return "Неизвестно", "Неизвестно"


@router.get(
    "",
    response_model=list[GroupedExplanations],
    summary="Получение объяснительных заведующим отделением",
)
def get_explanations_for_admin(
    db: Session = Depends(get_db),
    current_head: HeadOfDepartment = Depends(get_current_head),
):
    logger.info("Зав %s запросил объяснительные на проверку", current_head.login)

    explanations = db.query(Explanatory).filter(
        Explanatory.status == ExplanationStatus.SUBMITTED
    ).all()

    if not explanations:
        logger.info("Объяснительных на проверку нет")
        return []

    grouped = defaultdict(list)

    for exp in explanations:
        if use_mocks():
            student_mock = MOCK_STUDENTS.get(exp.id_student, {})
            group_name = student_mock.get("groupName", "Без группы")
            student_name = student_mock.get("fullName", "Неизвестно")
            sched_mock = MOCK_SCHEDULE.get(exp.id_pari, {})
            discipline_name = sched_mock.get("disciplineName", "Неизвестно")
            absence_date = sched_mock.get("date", "Неизвестно")
        else:
            group_name = _get_student_group(exp.id_student)
            student_name = _get_student_full_name(exp.id_student)
            discipline_name, absence_date = _get_schedule_info(exp.id_pari)

        item = ExplanationForAdmin(
            explanatory_id=exp.id,
            student_id=exp.id_student,
            student_name=student_name,
            discipline_name=discipline_name,
            absence_date=absence_date,
            cause=exp.cause,
            actions=exp.actions,
            status=exp.status.value,
            file_path=exp.file_path,
            date_write=exp.date_write,
        )
        grouped[group_name].append(item)

    logger.info("Найдено объяснительных: %d, групп: %d", len(explanations), len(grouped))
    return [
        GroupedExplanations(group_name=group, explanations=items)
        for group, items in grouped.items()
    ]
