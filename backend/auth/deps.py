from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Dict, Any
from database import get_db
from auth.core import decode_token  
from models.Head_of_department import Head_of_department

security = HTTPBearer()

def get_current_head(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Head_of_department:
    token = credentials.credentials
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось подтвердить учетные данные",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_token(token)
    if payload is None:
        raise credentials_exception

    login = payload.get("sub")
    if not isinstance(login, str):  
        raise credentials_exception

    head = db.query(Head_of_department
                    ).filter(Head_of_department.login == login).first()
    if head is None:
        raise credentials_exception

    return head

def get_current_student(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict[str, Any]:
    token = credentials.credentials
    payload = decode_token(token)
    
    if payload is None:
        raise HTTPException(status_code=401, detail="Невалидный токен")
        
    if payload.get("role") != "student":
        raise HTTPException(status_code=403, detail="Требуются права студента")
        
    return payload
