from pydantic import BaseModel, Field

class LoginRequest(BaseModel):
    login: str = Field(..., description="Логин")
    password: str = Field(..., description="Пароль")

class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT-токен доступа")
    token_type: str = Field("bearer", description="Тип токена (всегда 'bearer')")

class StudentLoginRequest(BaseModel):
    login: str = Field(..., description="Логин студента (email)")
    password: str = Field(..., description="Пароль студента")

class ExternalStudentData(BaseModel):
    id: int = Field(..., description="ID студента во внешней системе")
    fullName: str = Field(..., description="ФИО студента")
    livesInDormitory: bool = Field(..., description="Живёт ли в общежитии")
