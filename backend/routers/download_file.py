import logging
import os
from fastapi import APIRouter, Depends, HTTPException, Path
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from database import get_db
from auth.deps import get_current_head
from models.Explanatory import Explanatory
from models.Head_of_department import HeadOfDepartment

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin/explanations", tags=["Admin Explanations"])


@router.get(
    "/{explanatory_id}/file",
    summary="Скачать файл справки",
    description="Возвращает прикреплённый к объяснительной файл (справку/повестку). Если файла нет — 404.",
    responses={
        200: {"description": "Файл возвращён"},
        404: {"description": "Объяснительная не найдена, файл не прикреплён или отсутствует на сервере"},
    },
)
def download_file(
    explanatory_id: int = Path(..., description="ID объяснительной", example=1),
    db: Session = Depends(get_db),
    current_head: HeadOfDepartment = Depends(get_current_head),
):
    exp = db.query(Explanatory).filter(Explanatory.id == explanatory_id).first()
    if not exp:
        logger.warning("Объяснительная id=%s не найдена при скачивании файла", explanatory_id)
        raise HTTPException(status_code=404, detail="Объяснительная не найдена")
    if not exp.file_path:
        logger.warning("У объяснительной id=%s нет файла", explanatory_id)
        raise HTTPException(status_code=404, detail="К этой объяснительной не прикреплен файл")
    if not os.path.exists(exp.file_path):
        logger.warning("Файл отсутствует на сервере: %s", exp.file_path)
        raise HTTPException(status_code=404, detail="Файл отсутствует на сервере")

    logger.info("Зав %s скачивает файл для id=%s: %s", current_head.login, explanatory_id, exp.file_path)
    return FileResponse(path=exp.file_path, filename=os.path.basename(exp.file_path))
