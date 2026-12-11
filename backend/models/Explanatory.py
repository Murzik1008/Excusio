from sqlalchemy import Boolean, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column
from database import Base  
from datetime import datetime

class Explanatory(Base):
    __tablename__ = "explanatory"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    id_student: Mapped[int] = mapped_column(Integer(), nullable=False)
    skipped_at: Mapped[datetime] = mapped_column(DateTime(), nullable=False)
    needs_rewrite: Mapped[bool] = mapped_column(Boolean(), default=False)
    date_write: Mapped[datetime] = mapped_column(DateTime(), server_default=func.now())
    cause: Mapped[str] = mapped_column(String(), nullable=False)
    id_discipline: Mapped[int] = mapped_column(Integer(), nullable=False)
    actions: Mapped[str] = mapped_column(String(), nullable=False)
