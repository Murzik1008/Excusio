from pydantic import BaseModel, Field

class LoginRequest(BaseModel):
    login: str = Field(..., description="Логин")
    password: str = Field(..., description="Пароль")

class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT-токен доступа")
    token_type: str = Field("bearer", description="Тип токена (всегда 'bearer')")

class StudentLoginRequest(BaseModel):
    login: str = Field(..., description="Логин студента")
    password: str = Field(..., description="Пароль студента")

class ExternalStudentData(BaseModel):
    student_id: int = Field(..., description="ID студента")
    last_name: str = Field(..., description="Фамилия")
    first_name: str = Field(..., description="Имя")
    middle_name: str = Field(..., description="Отчество")
