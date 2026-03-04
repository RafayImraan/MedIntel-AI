from typing import Any


def classify_risk(probability: float) -> str:
    if probability < 35:
        return "Low"
    if probability < 70:
        return "Moderate"
    return "High"


def detect_abnormalities(structured: dict[str, Any]) -> dict[str, Any]:
    biomarkers = {item["name"]: item["value"] for item in structured.get("biomarkers", [])}

    findings = {
        "rules_triggered": [],
        "abnormal_biomarkers": [
            b for b in structured.get("biomarkers", []) if b.get("is_abnormal")
        ],
    }

    if biomarkers.get("hba1c", 0) > 6.5:
        findings["rules_triggered"].append("HbA1c > 6.5: diabetes risk")

    if biomarkers.get("ldl", 0) > 130 and biomarkers.get("sbp", 0) > 140:
        findings["rules_triggered"].append("LDL + blood pressure elevated: cardiovascular risk")

    if biomarkers.get("hemoglobin", 99) < 12:
        findings["rules_triggered"].append("Low hemoglobin: anemia risk")

    return findings
