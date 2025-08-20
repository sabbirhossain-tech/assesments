from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, conint
from typing import Optional, List
from sqlalchemy.orm import Session
from database import get_db_rw, get_db_ro, ping_ro, ping_rw
import crud

router = APIRouter(prefix="/api")

class StudentIn(BaseModel):
    roll_number: int = Field(..., ge=0)
    marks: conint(ge=0, le=100)  # type: ignore
    exam_year: int = Field(..., ge=1950, le=2100)

class StudentOut(BaseModel):
    roll_number: int
    marks: int
    exam_year: int

@router.get("/health")
def health():
    try:
        ping_rw()
        ping_ro()
        return {"status": "ok", "pgbouncer": "reachable", "master": "ok", "replica": "ok"}
    except Exception as e:
        return {"status": "degraded", "error": str(e)}

# --------- WRITE ENDPOINTS (use master) ----------
@router.post("/students", response_model=StudentOut)
def create_student(payload: StudentIn, db: Session = Depends(get_db_rw)):
    return crud.create_student(db, payload.roll_number, payload.marks, payload.exam_year)

@router.put("/students/{roll_number}/{exam_year}", response_model=Optional[StudentOut])
def update_student(
    roll_number: int,
    exam_year: int,
    marks: Optional[int] = Query(None, ge=0, le=100),
    new_exam_year: Optional[int] = Query(None, ge=1950, le=2100),
    db: Session = Depends(get_db_rw),
):
    obj = crud.update_student(db, roll_number, exam_year, marks, new_exam_year)
    if not obj:
        raise HTTPException(404, "student not found")
    return obj

@router.delete("/students/{roll_number}/{exam_year}")
def delete_student(roll_number: int, exam_year: int, db: Session = Depends(get_db_rw)):
    deleted = crud.delete_student(db, roll_number, exam_year)
    if deleted == 0:
        raise HTTPException(404, "student not found")
    return {"deleted": deleted}

# --------- READ ENDPOINTS (use replica) ----------
@router.get("/students/{roll_number}/{exam_year}", response_model=StudentOut)
def get_student(roll_number: int, exam_year: int, db: Session = Depends(get_db_ro)):
    obj = crud.get_student(db, roll_number, exam_year)
    if not obj:
        raise HTTPException(404, "student not found")
    return obj

@router.get("/students", response_model=List[StudentOut])
def list_students_by_year(
    year: int = Query(..., ge=1950, le=2100),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db_ro),
):
    return crud.list_by_year(db, year, limit, offset)

