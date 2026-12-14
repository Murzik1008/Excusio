from fastapi import APIRouter, HTTPException, status
from schemas.auth import StudentLoginRequest, ExternalStudentData, TokenResponse
from auth.core import create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login_student",
             response_model=TokenResponse,
             summary="Авторизация студента",
             responses={
                 401: {"description": "Неверный логин или пароль"},
                 422: {"description": "Ошибка валидации данных"}
                 }
             )
async def student_login(data: StudentLoginRequest):
    
    if data.login == "student" and data.password == "password":
        external_data = ExternalStudentData(
            student_id=12345,
            last_name="Иванов",
            first_name="Иван",
            middle_name="Иванович"
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль"
        )
    
    full_name = f"{external_data.last_name} {external_data.first_name} {external_data.middle_name}"

    access_token = create_access_token(data={
        "sub": str(external_data.student_id),
        "role": "student",
        "name": full_name
    })
    
    return {"access_token": access_token, "token_type": "bearer"}
