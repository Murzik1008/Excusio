from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from collections import defaultdict

from database import get_db
from auth.deps import get_current_head
from models.Explanatory import Explanatory, ExplanationStatus
from models.Head_of_department import Head_of_department
from schemas.AdminExplanationResponse import ExplanationForAdmin, GroupedExplanations

router = APIRouter(prefix="/admin/explanations", tags=["Admin Explanations"])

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
    mock_schedule = {
        101: {"discipline_name": "Математический анализ", "date": "2026-12-14T10:00:00"},
        102: {"discipline_name": "Физика", "date": "2026-12-14T12:00:00"},
        103: {"discipline_name": "Программирование", "date": "2026-12-14T14:00:00"},
    }

    grouped = defaultdict(list)

    for exp in explanations:
        student_info = mock_students.get(exp.id_student, {"name": "Неизвестно", "group": "Без группы"})
        schedule_info = mock_schedule.get(exp.id_pari, {"discipline_name": "Неизвестно", "date": "Неизвестно"})

        group_name = student_info["group"]

        item = ExplanationForAdmin(
            explanatory_id=exp.id,
            student_id=exp.id_student,
            student_name=student_info["name"],
            discipline_name=schedule_info["discipline_name"],
            absence_date=schedule_info["date"],
            cause=exp.cause,
            actions=exp.actions,
            status=exp.status.value,
            file_path=exp.file_path
        )
        grouped[group_name].append(item)

    result = [
        GroupedExplanations(group_name=group, explanations=items)
        for group, items in grouped.items()
    ]

    return result
