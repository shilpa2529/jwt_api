from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import Column, Integer, String, JSON
from sqlmodel import Field, Session, SQLModel, create_engine, select
from sshcalculations import subjectMarks, totalMarks, averageMarks, gradeAssignment

class Student_table(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    marks: str = Field(index=True)
    totalmarks: int | None = Field(default=None, index=True)
    average : int | None = Field(default=None, index=True)
    grade :  str = Field(index=True)

sqlite_file_name = "Student_table.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)



def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
    
def get_db():
    with Session(engine) as db:
        yield db
SessionDep = Annotated[Session, Depends(get_db)]

