from typing import Annotated
from fastapi import Depends, APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from models import Todos, User
from passlib.context import CryptContext
from database import SessionLocal
from sqlalchemy.orm import Session
from jose import jwt
from datetime import timedelta, datetime, timezone
from fastapi.security import OAuth2PasswordBearer
from models import UserRole
from router.auth import get_current_user

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


@router.get("/admin/todos")
def read_all_todos(user: user_dependency, db: db_dependency):
    if not user:
        return JSONResponse(status_code=401, content={"detail": "Unauthorized"})
    if user.get("role") != UserRole.admin:
        return JSONResponse(status_code=403, content={"detail": "Forbidden"})
    
    return db.query(Todos).all()