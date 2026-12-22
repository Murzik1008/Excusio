import httpx
from fastapi import APIRouter, HTTPException
from schemas.auth import StudentLoginRequest, ExternalStudentData, TokenResponse
from auth.core import create_access_token
from config import use_mocks
from mocks import MOCK_STUDENTS, MOCK_LOGINS
import logging

logger = logging.getLogger(__name__)

EXTERNAL_AUTH_URL = "https://fv4pvk8g-5080.euw.devtunnels.ms/api/Students/verify-dormitory"
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/login_student",
    response_model=TokenResponse,
    summary="Авторизация студента",
    responses={
        401: {"description": "Неверный логин или пароль"},
        422: {"description": "Ошибка валидации данных"},
        503: {"description": "Внешняя система недоступна"},
    },
)
async def student_login(data: StudentLoginRequest):
    logger.info("Вход студента: %s (%s)", data.login, "мок" if use_mocks() else "реальный API")
    if use_mocks():
        student_id = MOCK_LOGINS.get(data.login)
        if student_id is None:
            logger.warning("Неудачный вход студента (мок): %s", data.login)
            raise HTTPException(status_code=401, detail="Неверный логин или пароль")

        mock = MOCK_STUDENTS[student_id]
        external_data = ExternalStudentData(
            id=student_id,
            fullName=mock["fullName"],
            livesInDormitory=False,
        )
    else:
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    EXTERNAL_AUTH_URL,
                    json={"email": data.login, "password": data.password},
                    timeout=10.0,
                )
        except httpx.RequestError as e:
            logger.error("Ошибка запроса к Students: %s", e)
            raise HTTPException(status_code=503, detail="Внешняя система недоступна")

        if response.status_code != 200:
            logger.warning("Неудачный вход студента: %s (status=%s)", data.login, response.status_code)
            raise HTTPException(status_code=401, detail="Неверный логин или пароль")

        external_data = ExternalStudentData(**response.json())
    
    logger.info("Студент авторизован: id=%s name=%s", external_data.id, external_data.fullName)

    access_token = create_access_token(data={
        "sub": str(external_data.id),
        "role": "student",
        "name": external_data.fullName,
    })
    return {"access_token": access_token, "token_type": "bearer"}
