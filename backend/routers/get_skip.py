from sqlalchemy.orm import Session
from models.Explanatory import Explanatory, ExplanationStatus
from schemas.ExternalAbsenceItem import ExternalAbsenceItem
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db

router = APIRouter(prefix="/sync", tags=["Sync"])

@router.post("/manual")
def manual_sync(db: Session = Depends(get_db)):
    result = fetch_and_sync_absences(db)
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
    
    mock_response_data = [
        {"student_id": 12345, "pari_id": 101},
        {"student_id": 12345, "pari_id": 102},
        {"student_id": 67890, "pari_id": 103},
    ]

    absences = [ExternalAbsenceItem(**item) for item in mock_response_data]
    
    result = process_absences(db, absences)
    return result
