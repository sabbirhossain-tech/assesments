from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete
from models import StudentResult

def create_student(db: Session, roll_number: int, marks: int, exam_year: int) -> StudentResult:
    obj = StudentResult(roll_number=roll_number, marks=marks, exam_year=exam_year)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def get_student(db: Session, roll_number: int, exam_year: int) -> Optional[StudentResult]:
    return db.get(StudentResult, {"roll_number": roll_number, "exam_year": exam_year})

def list_by_year(db: Session, exam_year: int, limit: int = 100, offset: int = 0) -> List[StudentResult]:
    stmt = select(StudentResult).where(StudentResult.exam_year == exam_year).limit(limit).offset(offset)
    return list(db.execute(stmt).scalars())

def update_student(db: Session, roll_number: int, exam_year: int, marks: Optional[int] = None,
                   new_exam_year: Optional[int] = None) -> Optional[StudentResult]:
    values = {}
    if marks is not None:
        values["marks"] = marks
    if new_exam_year is not None:
        values["exam_year"] = new_exam_year  # will move row across partitions

    if not values:
        return get_student(db, roll_number, exam_year)

    stmt = (
        update(StudentResult)
        .where(StudentResult.roll_number == roll_number, StudentResult.exam_year == exam_year)
        .values(**values)
        .returning(StudentResult)
    )
    res = db.execute(stmt).scalar_one_or_none()
    db.commit()
    return res

def delete_student(db: Session, roll_number: int, exam_year: int) -> int:
    stmt = delete(StudentResult).where(
        StudentResult.roll_number == roll_number,
        StudentResult.exam_year == exam_year
    )
    res = db.execute(stmt)
    db.commit()
    return res.rowcount

