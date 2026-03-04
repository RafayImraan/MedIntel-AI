from fastapi import APIRouter
from pydantic import BaseModel

from app.services.summary_service import generate_patient_summary

router = APIRouter(prefix="/summary", tags=["summary"])


class SummaryRequest(BaseModel):
    structured_entities: dict
    abnormal_findings: dict
    prediction: dict


@router.post("")
def summary(req: SummaryRequest):
    output = generate_patient_summary(req.model_dump())
    return {"patient_summary": output}
