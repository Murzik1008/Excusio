from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.Head_of_department import Head_of_department
from auth.core import verify_password, create_access_token
from schemas.auth import LoginRequest, TokenResponse  

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login_head", response_model=TokenResponse,
             summary="Авторизация заведущего отделением",
             responses={
                 401: {"description": "Неверный логин или пароль"},
                 422: {"description": "Ошибка валидации данных"}
                 })
def login(data: LoginRequest, db: Session = Depends(get_db)):
    head = db.query(Head_of_department).filter(Head_of_department.login == data.login).first()
    
    if not head or not verify_password(data.password, head.has_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль"
        )
    
    access_token = create_access_token(data={
    "sub": head.login,
    "name": head.name,
})
    
    return {"access_token": access_token, "token_type": "bearer"}
