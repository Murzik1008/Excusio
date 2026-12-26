import enum
from sqlalchemy import Boolean, DateTime, Integer, String, Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column
from database import Base  
from datetime import datetime

class ExplanationStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    REJECTED = "REJECTED"
    ACCEPTED = "ACCEPTED"

class Explanatory(Base):
    __tablename__ = "explanatory"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    id_student: Mapped[int] = mapped_column(Integer, nullable=False)
    id_pari: Mapped[int] = mapped_column(Integer, nullable=False) 
    status: Mapped[ExplanationStatus] = mapped_column(
        SqlEnum(ExplanationStatus, name="explanation_status"), 
        default=ExplanationStatus.DRAFT, 
        nullable=False
    )
    is_respect: Mapped[bool] = mapped_column(Boolean, default=False)
    date_write: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    cause: Mapped[str | None] = mapped_column(String, nullable=True)
    actions: Mapped[str | None] = mapped_column(String, nullable=True)
    file_path: Mapped[str | None] = mapped_column(String, nullable=True)
