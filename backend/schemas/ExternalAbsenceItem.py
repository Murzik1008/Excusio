from pydantic import BaseModel, Field

class ExternalAbsenceItem(BaseModel):
    student_id: int = Field(..., description="ID студента во внешней системе")
    pari_id: int = Field(..., description="ID пары во внешней системе")
