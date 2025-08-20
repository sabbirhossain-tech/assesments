from sqlalchemy import Column, BigInteger, Integer, CheckConstraint
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class StudentResult(Base):
    __tablename__ = "student_results"
    # Composite PK to be valid with partitioning by exam_year
    roll_number = Column(BigInteger, primary_key=True, index=True)
    exam_year   = Column(Integer,   primary_key=True, index=True)
    marks       = Column(Integer,   nullable=False)

    __table_args__ = (
        CheckConstraint("marks >= 0 AND marks <= 100", name="marks_range_check"),
    )

