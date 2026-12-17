from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from collections import defaultdict
import httpx

from database import get_db
from auth.deps import get_current_head
from models.Explanatory import Explanatory, ExplanationStatus
from models.Head_of_department import Head_of_department
from schemas.AdminExplanationResponse import ExplanationForAdmin, GroupedExplanations

router = APIRouter(prefix="/admin/explanations", tags=["Admin Explanations"])

EXTERNAL_SCHEDULE_URL = "https://15f4lggn-7079.eun1.devtunnels.ms/api/Schedule/{id}/info"


@router.get("", response_model=list[GroupedExplanations])
def get_explanations_for_admin(
    db: Session = Depends(get_db),
    current_head: Head_of_department = Depends(get_current_head)
):
    explanations = db.query(Explanatory).filter(
        Explanatory.status == ExplanationStatus.SUBMITTED
    ).all()

    if not explanations:
        return []

    mock_students = {
        12345: {"name": "Иванов Иван Иванович", "group": "ИВТ-21"},
        67890: {"name": "Петрова Анна Сергеевна", "group": "ПИ-22"},
    }

    grouped = defaultdict(list)

    for exp in explanations:
        student_info = mock_students.get(
            exp.id_student,
            {"name": "Неизвестно", "group": "Без группы"}
        )

        discipline_name = "Неизвестно"
        absence_date = "Неизвестно"

        try:
            resp = httpx.get(
                EXTERNAL_SCHEDULE_URL.format(id=exp.id_pari),
                timeout=10.0
            )
            if resp.status_code == 200:
                data = resp.json()
                discipline_name = data.get("disciplineName", "Неизвестно")
                absence_date = data.get("date", "Неизвестно")
        except httpx.RequestError:
            pass

        group_name = student_info["group"]

        item = ExplanationForAdmin(
            explanatory_id=exp.id,
            student_id=exp.id_student,
            student_name=student_info["name"],
            discipline_name=discipline_name,
            absence_date=absence_date,
            cause=exp.cause,
            actions=exp.actions,
            status=exp.status.value,
            file_path=exp.file_path,
            date_write=exp.date_write,
        )
        grouped[group_name].append(item)

    result = [
        GroupedExplanations(group_name=group, explanations=items)
        for group, items in grouped.items()
    ]

    return result
