from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, conlist
from typing import Annotated
from sqlmodel import select

from db1 import create_db_and_tables, SessionDep, Student_table
from security1 import router as auth_router, get_current_active_user, User
from sshcalculations import totalMarks, averageMarks, gradeAssignment

app = FastAPI()

app.include_router(auth_router)

class StudentInput(BaseModel):
    name: str
    marks: conlist(float, min_length=5, max_length=5)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()




@app.get("/")
def home():
    return {"message": "Student API running with Auth"}


@app.post("/students")
def add_student(
    student: StudentInput,
    db: SessionDep,
    current_user: Annotated[User, Depends(get_current_active_user)]
):
   

    total = totalMarks(student.marks)
    average = averageMarks(student.marks)
    grade = gradeAssignment(average)

    marks_str = ",".join(map(str, student.marks))

    new_student = Student_table(
        name=student.name,
        marks=marks_str,
        totalmarks=total,
        average=average,
        grade=grade
    )

    db.add(new_student)
    db.commit()
    db.refresh(new_student)

    return {
        "message": f"Added by {current_user.username}",
        "data": {
            "name": new_student.name,
            "marks": student.marks,
            "total": new_student.totalmarks,
            "average": new_student.average,
            "grade": new_student.grade
        }
    }

@app.put("/students/id/{id}")
def update_student(
    id: int,
    student: StudentInput,
    db: SessionDep,
    current_user: Annotated[User, Depends(get_current_active_user)]
):
    db_student = db.exec(
        select(Student_table).where(Student_table.id == id)
    ).first()

    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")

    db_student.name = student.name
    db_student.marks = ",".join(map(str, student.marks))
    db_student.totalmarks = totalMarks(student.marks)
    db_student.average = averageMarks(student.marks)
    db_student.grade = gradeAssignment(db_student.average)

    db.commit()
    db.refresh(db_student)

    return {"message": "Updated successfully"}

@app.get("/students")
def get_students(
    db: SessionDep,
    current_user: Annotated[User, Depends(get_current_active_user)]
):
    return db.exec(select(Student_table)).all()


@app.get("/students/id/{id}")
def get_student(
    id: int,
    db: SessionDep,
    current_user: Annotated[User, Depends(get_current_active_user)]
):

    student = db.exec(
        select(Student_table).where(Student_table.id == id)
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    return student

@app.delete("/students/id/{id}")
def delete_student(
    id: int,
    db: SessionDep,
    current_user: Annotated[User, Depends(get_current_active_user)]
):

    student = db.exec(
        select(Student_table).where(Student_table.id == id)
    ).first()

    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    db.delete(student)
    db.commit()

    return {"message": f"Deleted by {current_user.username}"}

