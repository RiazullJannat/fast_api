from typing import Annotated
from fastapi import Depends, APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from models import User
from passlib.context import CryptContext
from database import SessionLocal
from sqlalchemy.orm import Session


router = APIRouter()


bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

@router.post("/register")
def register_endpoint(request: RegisterRequest, db: db_dependency):
    user_model = User(
        username=request.username,
        email=request.email,
        hashed_password=bcrypt_context.hash(request.password),  # Hash the password before storing it
        role="user",  # Default role for new users
        is_active=True  # Set the user as active by default
    )
    db.add(user_model)
    db.commit()
    db.refresh(user_model)
    return JSONResponse(content={"message": "User registered successfully", "user_id": user_model.id}, status_code=201)