

from fastapi import FastAPI, Path, Query, HTTPException
import json
from pydantic import BaseModel, Field
from typing import Annotated, Optional
from fastapi.responses import JSONResponse

app = FastAPI()

class Student(BaseModel):
    id: Annotated[str, Field(..., description="Student id of the student",example="S001")]
    name: Annotated[str, Field(..., description="Student name")]
    age: Annotated[int, Field(..., gt=0,lt=100, description="age of the student",example="12")]
    student_class: Annotated[int, Field(..., gt=0,lt=13)]
    roll: Annotated[int, Field(..., gt=0,lt=101)]
    Math_marks: Annotated[int, Field(..., gt=0,lt=101)]
    English_marks: Annotated[int, Field(..., gt=0,lt=101)]
    Science_marks: Annotated[int, Field(..., gt=0,lt=101)]
    phone: Annotated[str, Field(...,example="01700000000")]
    
# update student model to make all fields optional except for the id field
class StudentUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0, lt=100)]
    student_class: Annotated[Optional[int], Field(default=None, gt=0, lt=13)]
    roll: Annotated[Optional[int], Field(default=None, gt=0, lt=101)]
    Math_marks: Annotated[Optional[int], Field(default=None, gt=0, lt=101)]
    English_marks: Annotated[Optional[int], Field(default=None, gt=0, lt=101)]
    Science_marks: Annotated[Optional[int], Field(default=None, gt=0, lt=101)]
    phone: Annotated[Optional[str], Field(default=None)]


def load_data():
    with open('students.json', 'r') as f:
        data = json.load(f)
        return data
def save_data(data):
    with open('students.json', 'w') as f:
        json.dump(data, f, indent=4)

@app.get("/")
def read_root():
    return {"message": "FastAPI is working!"}

@app.get("/students")
def read_students(
                    sorted_by : str = Query(...,description = "the field to sort the students by", example="age"),
                    order : str = Query("asc", description = "the order of sorting, either 'asc' for ascending or 'desc' for descending", example="asc")
                  ):
    valid_fields = ["age", "class", "roll", "Math marks", "English marks", "Science marks"]
    if sorted_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid field. Valid fields are: {', '.join(valid_fields)}")
    data = load_data()
    sorted_data = list(data.values())
    sorted_data.sort(key = lambda x: x[sorted_by], reverse=(order == "desc"))
    return sorted_data

@app.get("/students/{student_id}")
def read_student_by_id(student_id: str = Path(..., description = "the Id of the student", example="s001")):
    data = load_data()
    if student_id in data:
        return data[student_id]
    else:
        raise HTTPException(status_code=404, detail="Student not found")

@app.post("/students")
def create_student(student: Student):
    data = load_data()
    if student.id in data:
        raise HTTPException(status_code=400, detail="Student with this ID already exists")
    data[student.id] = student.model_dump(exclude=["id"])
    save_data(data)
    return JSONResponse(status_code=201, content={"message": "Student created successfully", "student_id": student.id})

@app.put("/students/{student_id}")
def update_student(student_id:str, student: StudentUpdate):
    data = load_data()
    if student_id not in data: 
        raise HTTPException(status_code=404, detail="Student not found")
    data[student_id].update(student.model_dump(exclude_unset=True))
    save_data(data)
    return JSONResponse(status_code=200, content={"message": "Student updated successfully", "student_id": student_id})

@app.delete("/students/{student_id}")
def delete_student(student_id: str):
    data = load_data()
    if student_id not in data:
        raise HTTPException(status_code=404, detail="Student not found")
    del data[student_id]
    save_data(data)
    return JSONResponse(status_code=200, content={"message": "Student deleted successfully", "student_id": student_id})


