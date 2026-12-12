from fastapi import Depends, FastAPI, HTTPException
from database import SessionLocal, engine
from sqlalchemy.orm import Session
import models
from models import Todos
from typing import Annotated
from pydantic import BaseModel, Field

app = FastAPI()

class TodoCreate(BaseModel):
    title: str
    description: str | None = Field(default=None, max_length=200, description="Optional description of the todo item")
    priority: int = Field(..., ge=1, le=5, description="Priority of the todo item (1-5)")
    completed: bool = Field(default=False, description="Indicates whether the todo item is completed")


models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

@app.get("/")
def read_todos(db: db_dependency):
    return db.query(Todos).all()

@app.get("/todos/{todo_id}")
def read_todo(todo_id: int, db: db_dependency):
    data=db.query(Todos).filter(Todos.id == todo_id).first()
    if not data:
        raise HTTPException(status_code=404, detail="Todo not found")
    return data

@app.post("/todos/", status_code=201)
def create_todo(todo: TodoCreate, db: db_dependency):
    new_todo = Todos(**todo.model_dump())
    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)
    return {"message": "Todo created successfully", "todo": new_todo}
