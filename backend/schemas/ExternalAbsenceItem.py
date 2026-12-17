from pydantic import BaseModel, Field

class ExternalAbsenceItem(BaseModel):
    student_id: int = Field(..., alias="idStudent", description="ID студента")
    pari_id: int = Field(..., alias="idLesson", description="ID пары")

    model_config = {"populate_by_name": True}
