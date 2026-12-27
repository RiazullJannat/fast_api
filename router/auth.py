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


class LoginRequest(BaseModel):
    email: str
    password: str


def authenticate_user(db: Session, email: str, password: str):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.hashed_password):
        return False
    return user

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


@router.post("/login")
def login_endpoint(request: LoginRequest, db: db_dependency):
    user = authenticate_user(db, request.email, request.password)
    if not user:
        return JSONResponse(content={"message": "Invalid credentials"}, status_code=401)
    return {
        "message": "Login successful",
        "data": {"id": user.id, "username": user.username, "email": user.email, "role": user.role},
    }
