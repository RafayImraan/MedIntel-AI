from fastapi import APIRouter
from pydantic import BaseModel

from app.services.entity_service import extract_medical_entities
from app.services.parser_service import clean_text

router = APIRouter(prefix="/extract", tags=["extract"])


class ExtractRequest(BaseModel):
    text: str


@router.post("")
def extract_entities(req: ExtractRequest):
    cleaned = clean_text(req.text)
    structured = extract_medical_entities(cleaned)
    return {"structured_entities": structured.model_dump()}
