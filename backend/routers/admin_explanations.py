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
from models.Head_of_department import Head_of_department
from schemas.AdminExplanationResponse import ExplanationForAdmin, GroupedExplanations

router = APIRouter(prefix="/admin/explanations", tags=["Admin Explanations"])

EXTERNAL_SCHEDULE_URL = "https://wlwm1j9s-7079.euw.devtunnels.ms/api/Schedule/{id}/info"
EXTERNAL_STUDENT_GROUP_URL = "https://fv4pvk8g-5080.euw.devtunnels.ms/api/Students/{id}/group"


def _get_student_group(student_id: int) -> str:
    api_key = os.getenv("EXTERNAL_API_KEY")
    if not api_key:
        return "Без группы"
    try:
        resp = httpx.get(
            EXTERNAL_STUDENT_GROUP_URL.format(id=student_id),
            headers={"X-Api-Key": api_key, "Accept": "application/json"},
            timeout=10.0,
        )
        if resp.status_code == 200:
            data = resp.json()
            return data.get("groupName", "Без группы")
    except httpx.RequestError:
        pass
    return "Без группы"


@router.get(
    "",
    response_model=list[GroupedExplanations],
    summary="Получение объяснительных заведующим отделением",
)
def get_explanations_for_admin(
    db: Session = Depends(get_db),
    current_head: Head_of_department = Depends(get_current_head),
):
    explanations = db.query(Explanatory).filter(
        Explanatory.status == ExplanationStatus.SUBMITTED
    ).all()

    if not explanations:
        return []

    grouped = defaultdict(list)

    for exp in explanations:
        discipline_name = "Неизвестно"
        absence_date = "Неизвестно"

        if use_mocks():
            student_mock = MOCK_STUDENTS.get(exp.id_student, {})
            group_name = student_mock.get("groupName", "Без группы")
            student_name = student_mock.get("fullName", "Неизвестно")
            sched_mock = MOCK_SCHEDULE.get(exp.id_pari, {})
            discipline_name = sched_mock.get("disciplineName", "Неизвестно")
            absence_date = sched_mock.get("date", "Неизвестно")
        else:
            group_name = _get_student_group(exp.id_student)
            student_name = "Неизвестно"  # ФИО пока нет в этом эндпоинте

            try:
                resp = httpx.get(
                    EXTERNAL_SCHEDULE_URL.format(id=exp.id_pari),
                    timeout=10.0,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    discipline_name = data.get("disciplineName", "Неизвестно")
                    absence_date = data.get("date", "Неизвестно")
            except httpx.RequestError:
                pass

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

    return [
        GroupedExplanations(group_name=group, explanations=items)
        for group, items in grouped.items()
    ]
