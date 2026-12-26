from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from auth.deps import get_current_student
from ai_improve import improve_cause, improve_actions
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/student/explanations", tags=["AI Improve"])

class ImproveTextRequest(BaseModel):
    text: str

class ImproveTextResponse(BaseModel):
    text: str

@router.post("/improve-cause", response_model=ImproveTextResponse, summary="Стилизовать причину")
def improve_cause_endpoint(
    data: ImproveTextRequest,
    current_student: dict = Depends(get_current_student),
):
    if not data.text.strip():
        raise HTTPException(400, "Введите текст причины перед стилизацией")
    try:
        return ImproveTextResponse(text=improve_cause(data.text))
    except Exception as e:
        logger.exception("AI-сервис недоступен (improve-cause): %s", e)
        raise HTTPException(503, f"AI-сервис недоступен: {str(e)}")

@router.post("/improve-actions", response_model=ImproveTextResponse, summary="Стилизовать действия")
def improve_actions_endpoint(
    data: ImproveTextRequest,
    current_student: dict = Depends(get_current_student),
):
    if not data.text.strip():
        raise HTTPException(400, "Введите текст действий перед стилизацией")
    try:
        return ImproveTextResponse(text=improve_actions(data.text))
    except Exception as e:
        logger.exception("AI-сервис недоступен (improve-actions): %s", e)
        raise HTTPException(503, f"AI-сервис недоступен: {str(e)}")
