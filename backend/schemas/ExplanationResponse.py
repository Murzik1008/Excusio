from pydantic import BaseModel

class ExplanationResponse(BaseModel):
    message: str
    updated_ids: list[int]
