from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from database import Base  

class Head_of_department(Base):
    __tablename__ = "head_of_department"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(), nullable=False)
    has_password: Mapped[str] = mapped_column(String(), nullable=False)
    login: Mapped[str] = mapped_column(String(), nullable=False)
