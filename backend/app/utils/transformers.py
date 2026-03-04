from datetime import datetime
from typing import Any


def build_feature_map(structured_entities: dict[str, Any]) -> dict[str, float]:
    biomarkers = {item["name"]: item["value"] for item in structured_entities.get("biomarkers", [])}
    return {
        "age": float(structured_entities.get("patient_age") or 45),
        "hba1c": float(biomarkers.get("hba1c", 5.4)),
        "ldl": float(biomarkers.get("ldl", 100)),
        "sbp": float(biomarkers.get("sbp", 120)),
        "dbp": float(biomarkers.get("dbp", 80)),
        "wbc": float(biomarkers.get("wbc", 7.0)),
        "hemoglobin": float(biomarkers.get("hemoglobin", 13.5)),
    }


def timestamp_id(prefix: str = "pt") -> str:
    return f"{prefix}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
