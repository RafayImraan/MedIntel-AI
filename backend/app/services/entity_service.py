import re
from dataclasses import dataclass

from app.schemas.report import LabBiomarker, StructuredEntities
from app.services.parser_service import extract_biomarkers_with_regex
from app.services.transformer_ner_service import extract_transformer_entities

SYMPTOM_TERMS = ["fatigue", "thirst", "dizziness", "chest pain", "headache", "shortness of breath"]
DIAGNOSIS_TERMS = ["diabetes", "hypertension", "anemia", "cardiovascular disease", "ckd"]
MEDICATION_TERMS = ["metformin", "insulin", "atorvastatin", "amlodipine", "lisinopril"]

REFERENCE_RANGES = {
    "hba1c": (4.0, 5.6, "%"),
    "ldl": (0, 99, "mg/dL"),
    "wbc": (4.0, 11.0, "K/uL"),
    "hemoglobin": (12.0, 17.5, "g/dL"),
    "sbp": (90, 120, "mmHg"),
    "dbp": (60, 80, "mmHg"),
}

try:
    import spacy

    _nlp = spacy.blank("en")
except Exception:  # pragma: no cover
    _nlp = None


@dataclass
class ExtractedContext:
    age: int | None
    gender: str | None


def _extract_age_gender(text: str) -> ExtractedContext:
    age_match = re.search(r"(?:age|years old)\s*[:=]?\s*(\d{1,3})", text, flags=re.IGNORECASE)
    gender_match = re.search(r"\b(male|female|man|woman)\b", text, flags=re.IGNORECASE)
    age = int(age_match.group(1)) if age_match else None
    gender = gender_match.group(1).lower() if gender_match else None
    return ExtractedContext(age=age, gender=gender)


def _extract_terms(text: str, terms: list[str], transformer_entities: list[str]) -> list[str]:
    hits = []
    lower = text.lower()
    for term in terms:
        if term in lower:
            hits.append(term)

    if _nlp is not None:
        doc = _nlp(text)
        token_text = {t.text.lower() for t in doc}
        for term in terms:
            if term in token_text and term not in hits:
                hits.append(term)

    for entity in transformer_entities:
        for term in terms:
            if term in entity and term not in hits:
                hits.append(term)

    return hits


def _biomarker_payload(name: str, value: float) -> LabBiomarker:
    low, high, unit = REFERENCE_RANGES[name]
    is_abnormal = value < low or value > high
    reference_range = f"{low}-{high} {unit}"
    return LabBiomarker(name=name, value=value, unit=unit, reference_range=reference_range, is_abnormal=is_abnormal)


def extract_medical_entities(text: str) -> StructuredEntities:
    ctx = _extract_age_gender(text)
    biomarker_values = extract_biomarkers_with_regex(text)
    transformer_entities = extract_transformer_entities(text).get("entities", [])

    biomarkers: list[LabBiomarker] = []
    for key, value in biomarker_values.items():
        if key in REFERENCE_RANGES:
            biomarkers.append(_biomarker_payload(key, float(value)))

    return StructuredEntities(
        patient_age=ctx.age,
        gender=ctx.gender,
        symptoms=_extract_terms(text, SYMPTOM_TERMS, transformer_entities),
        diagnoses=_extract_terms(text, DIAGNOSIS_TERMS, transformer_entities),
        medications=_extract_terms(text, MEDICATION_TERMS, transformer_entities),
        biomarkers=biomarkers,
    )
