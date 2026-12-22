import httpx
from datetime import date
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends
from database import get_db
from models.Explanatory import Explanatory, ExplanationStatus
from schemas.ExternalAbsenceItem import ExternalAbsenceItem
from config import use_mocks
from mocks import MOCK_ABSENCES
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/sync", tags=["Sync"])

EXTERNAL_ABSENCE_URL = "https://9qgkrmv3-7230.euw.devtunnels.ms/api/Attendance/absences"

@router.post("/manual", summary="Синхронизация пропусков")
def manual_sync(db: Session = Depends(get_db)):
    logger.info("Ручная синхронизация запущена")
    result = fetch_and_sync_absences(db)
    logger.info("Синхронизация завершена: %s", result)
    return {"message": "Синхронизация завершена", "details": result}

def process_absences(db: Session, absences: list[ExternalAbsenceItem]):
    added_count = 0
    for item in absences:
        existing = db.query(Explanatory).filter(
            Explanatory.id_student == item.student_id,
            Explanatory.id_pari == item.pari_id
        ).first()
        if not existing:
            db.add(Explanatory(
                id_student=item.student_id,
                id_pari=item.pari_id,
                status=ExplanationStatus.DRAFT
            ))
            added_count += 1
    db.commit()
    return {"added": added_count}

def fetch_and_sync_absences(db: Session):
    if use_mocks():
        logger.info("Синхронизация: режим моков, записей=%d", len(MOCK_ABSENCES))
        absences = [ExternalAbsenceItem(**item) for item in MOCK_ABSENCES]
    else:
        today = date.today().isoformat()
        logger.info("Синхронизация: запрос к Attendance за %s", today)
        try:
            response = httpx.get(
                EXTERNAL_ABSENCE_URL,
                params={"date": today},
                timeout=10.0,
            )
            response.raise_for_status()
        except httpx.RequestError as e:
            logger.error("Ошибка запроса к Attendance: %s", e)
            raise
        absences = [ExternalAbsenceItem.model_validate(item) for item in response.json()]
    return process_absences(db, absences)
