import os
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from database import get_db
from auth.deps import get_current_head
from models.Explanatory import Explanatory
from models.Head_of_department import Head_of_department

router = APIRouter(prefix="/admin/explanations", tags=["Admin Explanations"])

@router.get("/{explanatory_id}/file", summary="Скачать файл справки")
def download_file(
    explanatory_id: int,
    db: Session = Depends(get_db),
    current_head: Head_of_department = Depends(get_current_head)
):
    exp = db.query(Explanatory).filter(Explanatory.id == explanatory_id).first()
    
    if not exp:
        raise HTTPException(status_code=404, detail="Объяснительная не найдена")
    
    if not exp.file_path:
        raise HTTPException(status_code=404, detail="К этой объяснительной не прикреплен файл")
    
    if not os.path.exists(exp.file_path):
        raise HTTPException(status_code=404, detail="Файл отсутствует на сервере")
    
    return FileResponse(path=exp.file_path, filename=os.path.basename(exp.file_path))
