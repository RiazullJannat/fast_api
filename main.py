

from fastapi import FastAPI, Path, Query, HTTPException
import json
from pydantic import BaseModel, Field
from typing import Annotated, Optional
from fastapi.responses import JSONResponse

app = FastAPI()

class Student(BaseModel):
    name: str = Annotated[str, Field(..., description="The name of the student", example="John Doe")]
    age: int = Annotated[int, Field(description="The age of the student", example=15)]
    class_: str = Annotated[str, Field(..., alias="class", description="The class of the student", example="10th Grade")]
    roll: int = Annotated[int, Field(..., description="The roll number of the student", example=23)]
    math_marks: float = Annotated[float, Field(..., alias="Math marks", description="The Math marks of the student", example=85.5)]
    english_marks: float = Annotated[float, Field(..., alias="English marks", description="The English marks of the student", example=90.0)]
    science_marks: float = Annotated[float, Field(..., alias="Science marks", description="The Science marks of the student", example=88.0)]
    phone: str = Annotated[str, Field(..., description="The phone number of the student", example="123-456-7890")]
    
# update student model to make all fields optional except for the id field
class StudentUpdate(BaseModel):
    name: str = Annotated[Optional[str], Field(default=None, description="The name of the student", example="John Doe")]
    age: int = Annotated[Optional[int], Field(default=None, description="The age of the student", example=15)]
    class_: str = Annotated[Optional[str], Field(default=None, alias="class", description="The class of the student", example="10th Grade")]
    roll: int = Annotated[Optional[int], Field(default=None, description="The roll number of the student", example=23)]
    math_marks: float = Annotated[Optional[float], Field(default=None, alias="Math marks", description="The Math marks of the student", example=85.5)]
    english_marks: float = Annotated[Optional[float], Field(default=None, alias="English marks", description="The English marks of the student", example=90.0)]
    science_marks: float = Annotated[Optional[float], Field(default=None, alias="Science marks", description="The Science marks of the student", example=88.0)]
    phone: str = Annotated[Optional[str], Field(default=None, description="The phone number of the student", example="123-456-7890")]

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