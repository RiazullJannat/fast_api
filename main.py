from fastapi import Depends, FastAPI, HTTPException
from database import SessionLocal, engine
from sqlalchemy.orm import Session
import models
from models import Todos
from typing import Annotated, Optional
from pydantic import BaseModel, Field
from router import auth, admin
from router.auth import get_current_user

app = FastAPI()

class TodoCreate(BaseModel):
    title: str
    description: str | None = Field(default=None, max_length=200, description="Optional description of the todo item")
    priority: int = Field(..., ge=1, le=5, description="Priority of the todo item (1-5)")
    completed: bool = Field(default=False, description="Indicates whether the todo item is completed")
    
class TodoUpdate(BaseModel):
    title: Optional[str] = Field(default=None, description="Optional title of the todo item")
    description: Optional[str] = Field(default=None, max_length=200, description="Optional description of the todo item")
    priority: Optional[int] = Field(default=None, ge=1, le=5, description="Priority of the todo item (1-5)")
    completed: Optional[bool] = Field(default=None, description="Indicates whether the todo item is completed")


models.Base.metadata.create_all(bind=engine)


app.include_router(auth.router)
app.include_router(admin.router)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

@app.get("/")
def read_todos(user: user_dependency, db: db_dependency):
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return db.query(Todos).filter(Todos.created_by == user.get("id")).all()

@app.get("/todos/{todo_id}")
def read_todo(user: user_dependency, todo_id: int, db: db_dependency):
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    data=db.query(Todos).filter(Todos.created_by == user.get("id")).filter(Todos.id == todo_id).first()
    if not data:
        raise HTTPException(status_code=404, detail="Todo not found")
    return data

@app.post("/todos/")
def create_todo(user: user_dependency, todo: TodoCreate, db: db_dependency):
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    new_todo = Todos(**todo.model_dump(), created_by=user.get("id"))
    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)
    return {"message": "Todo created successfully", "todo": new_todo}

@app.put("/todos/{todo_id}")
def update_todo(user: user_dependency, todo_id: int, todo: TodoUpdate, db: db_dependency):
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    data = db.query(Todos).filter(Todos.created_by == user.get("id")).filter(Todos.id == todo_id).first()
    if not data:
        raise HTTPException(status_code=404, detail="Todo not found")
    for key, value in todo.model_dump(exclude_unset=True).items():
        setattr(data, key, value)
    db.commit()
    db.refresh(data)
    return {"message": "Todo updated successfully", "todo": data}
@app.delete("/todos/{todo_id}")

def delete_todo(user: user_dependency, todo_id: int, db: db_dependency):
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    data = db.query(Todos).filter(Todos.created_by == user.get("id")).filter(Todos.id == todo_id).first()
    if not data:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(data)
    db.commit()
    return {"message": "Todo deleted successfully"}
