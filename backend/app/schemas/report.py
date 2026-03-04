from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class LabBiomarker(BaseModel):
    name: str
    value: float
    unit: str
    reference_range: str | None = None
    is_abnormal: bool = False


class StructuredEntities(BaseModel):
    patient_age: int | None = None
    gender: str | None = None
    symptoms: list[str] = Field(default_factory=list)
    diagnoses: list[str] = Field(default_factory=list)
    medications: list[str] = Field(default_factory=list)
    biomarkers: list[LabBiomarker] = Field(default_factory=list)


class RiskOutput(BaseModel):
    risk_probability: float
    risk_category: str
    disease: str
    confidence: float
    top_features: list[dict[str, Any]]


class ReportCreate(BaseModel):
    patient_id: str
    source_file: str
    extracted_text: str
    structured_entities: dict[str, Any]
    abnormal_findings: dict[str, Any]
    prediction: dict[str, Any]
    summary: str


class ReportResponse(BaseModel):
    id: int
    patient_id: str
    source_file: str
    structured_entities: dict[str, Any]
    abnormal_findings: dict[str, Any]
    prediction: dict[str, Any]
    summary: str
    created_at: datetime

    class Config:
        from_attributes = True
