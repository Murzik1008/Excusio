from pydantic import BaseModel

class ExplanationDraftResponse(BaseModel):
    explanatory_id: int
    id_pari: int
    discipline_name: str
    absence_date: str  
    status: str
