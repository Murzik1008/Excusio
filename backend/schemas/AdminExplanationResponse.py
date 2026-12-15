from pydantic import BaseModel, Field
from datetime import datetime

class ExplanationForAdmin(BaseModel):
    explanatory_id: int
    student_id: int
    student_name: str
    discipline_name: str
    absence_date: str
    cause: str | None
    actions: str | None
    status: str
    file_path: str | None
    date_write: datetime | None

class GroupedExplanations(BaseModel):
    group_name: str
    explanations: list[ExplanationForAdmin]

class ExplanationCheckRequest(BaseModel):
    is_respect: bool = Field(..., description="Уважительная ли причина")
