import os
import httpx
from fastapi import APIRouter, HTTPException
from schemas.auth import StudentLoginRequest, ExternalStudentData, TokenResponse
from auth.core import create_access_token
from config import use_mocks
from mocks import MOCK_STUDENTS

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
    if use_mocks():
        mock_student_id = 5
        if data.login == "student1":
            mock_student_id = 5
        elif data.login == "student2":
            mock_student_id = 6
        elif data.login == "student3":
            mock_student_id = 7

        mock = MOCK_STUDENTS[mock_student_id]
        external_data = ExternalStudentData(
            id=mock_student_id,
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
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Внешняя система недоступна")

        if response.status_code != 200:
            raise HTTPException(status_code=401, detail="Неверный логин или пароль")

        external_data = ExternalStudentData(**response.json())

    access_token = create_access_token(data={
        "sub": str(external_data.id),
        "role": "student",
        "name": external_data.fullName,
    })
    return {"access_token": access_token, "token_type": "bearer"}
