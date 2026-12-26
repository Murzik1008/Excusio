import logging
import uuid
import os
import shutil
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from database import get_db
from auth.deps import get_current_student
from models.Explanatory import Explanatory, ExplanationStatus

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/student/explanations", tags=["Student Explanations"])

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.patch(
    "/submit-group",
    summary="Отправка объяснительных",
    description="Отправляет одну объяснительную сразу за несколько прогулов (ID через запятую). Прикрепляет файл, если он есть, и переводит записи в статус SUBMITTED.",
    responses={
        200: {"description": "Объяснительная отправлена"},
        400: {"description": "Неверный формат ID или некоторые записи не найдены/уже обработаны"},
    },
)
async def submit_group_explanation(
    explanatory_ids: str = Form(..., description="Список ID через запятую, например: 1,2,3"),
    cause: str = Form(..., description="Причина отсутствия"),
    actions: str = Form(..., description="Что студент предпримет"),
    file: UploadFile | None = File(None, description="Справка/документ (опционально)"),
    db: Session = Depends(get_db),
    current_student: dict = Depends(get_current_student),
):
    student_id = int(current_student["sub"])

    try:
        ids = [int(x.strip()) for x in explanatory_ids.split(",") if x.strip()]
    except ValueError:
        logger.warning("Студент %s передал неверный формат explanatory_ids: %s", student_id, explanatory_ids)
        raise HTTPException(400, "Неверный формат explanatory_ids")

    logger.info("Студент %s отправляет объяснительную ids=%s", student_id, ids)

    explanations = db.query(Explanatory).filter(
        Explanatory.id.in_(ids),
        Explanatory.id_student == student_id,
        Explanatory.status.in_([ExplanationStatus.DRAFT, ExplanationStatus.REJECTED]),
    ).all()

    if len(explanations) != len(ids):
        logger.warning("Студент %s: часть записей не найдена или уже обработана (ids=%s)", student_id, ids)
        raise HTTPException(400, "Некоторые записи не найдены или уже обработаны")

    file_path = None
    if file:
        filename = file.filename or "unknown"
        file_extension = os.path.splitext(filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        logger.info("Сохранён файл: %s", file_path)

    for exp in explanations:
        exp.cause = cause
        exp.actions = actions
        exp.date_write = datetime.now()
        exp.status = ExplanationStatus.SUBMITTED
        if file_path:
            exp.file_path = file_path

    db.commit()
    logger.info("Объяснительная отправлена: student=%s ids=%s file=%s", student_id, ids, bool(file_path))

    return {
        "message": f"Объяснительная отправлена за {len(explanations)} пар.",
        "updated_ids": [exp.id for exp in explanations],
    }
