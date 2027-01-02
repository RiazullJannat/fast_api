from typing import Annotated
from fastapi import Depends, APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from models import User
from passlib.context import CryptContext
from database import SessionLocal
from sqlalchemy.orm import Session
from jose import jwt
from datetime import timedelta, datetime, timezone
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from models import UserRole
from typing import Optional

SECRET_KEY = "52b4a019680ea0874c74b70ef33f71fba30b8071e084ec52e213764e5f44b1a0"
ALGORITHM = "HS256"

OAuth2_bearer = OAuth2PasswordBearer(tokenUrl="token")

router = APIRouter()


bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str
    phone_number: str | None = None  # Optional phone number field

class updateRequest(BaseModel):
    username: Optional[str] = Field(default=None, description="Optional username of the user")
    phone_number: Optional[str] = Field(default=None, max_length=20, description="Optional phone number of the user")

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

def create_access_token(username:str, user_id:int, role: UserRole, expires_delta: timedelta ):
    encode = {"sub":username, "id":user_id, "role": role}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({"exp":expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token:Annotated[str, Depends(OAuth2_bearer)]):
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    username: str = payload.get("sub")
    user_id: int = payload.get("id")
    role: UserRole = payload.get("role")
    if username is None or user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    return {"username": username, "id": user_id, "role": role}

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

@router.post("/register")
def register_endpoint(request: RegisterRequest, db: db_dependency):
    user_model = User(
        username=request.username,
        email=request.email,
        hashed_password=bcrypt_context.hash(request.password),  # Hash the password before storing it
        role="user",  # Default role for new users
        is_active=True,  # Set the user as active by default
        phone_number=request.phone_number  # Store the phone number if provided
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
        "access_token": create_access_token(user.username, user.id, user.role, timedelta(minutes=30)) 
    }
    
@router.post("/token")
def swagger_login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=30))
    return {"access_token": token, "token_type": "bearer"}

@router.put("/update-me")
def update_me(user: user_dependency,db: db_dependency, request: updateRequest):
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    data = db.query(User).filter(User.id == user.get("id")).first()
    
    for key, value in request.model_dump(exclude_unset=True).items():
        setattr(data, key, value)
    db.commit() 
    db.refresh(data)
    return {"message": "User updated successfully", "user": data}