from fastapi import Depends, FastAPI, HTTPException
from database import SessionLocal, engine
from sqlalchemy.orm import Session
import models
from models import Todos
from typing import Annotated

app = FastAPI()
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
