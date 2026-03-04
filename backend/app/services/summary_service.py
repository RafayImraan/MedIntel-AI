from typing import Any


def generate_patient_summary(payload: dict[str, Any]) -> str:
    risk = payload["prediction"]["risk_category"]
    disease = payload["prediction"]["disease"]
    probability = payload["prediction"]["risk_probability"]
    rules = payload["abnormal_findings"].get("rules_triggered", [])

    biomarkers = payload["structured_entities"].get("biomarkers", [])
    abnormal = [b for b in biomarkers if b.get("is_abnormal")]

    marker_lines = ", ".join(
        f"{m['name']} ({m['value']} {m['unit']})" for m in abnormal[:4]
    ) or "No major abnormal biomarkers were detected."

    rule_text = "; ".join(rules) if rules else "No critical rule-based alerts fired."

    recommendations = [
        "Maintain regular follow-up with your healthcare provider.",
        "Adopt a heart-healthy and low-refined-sugar diet.",
        "Aim for at least 150 minutes of moderate exercise per week.",
        "Track blood pressure and key labs over time.",
    ]

    return (
        f"Your report suggests a {risk.lower()} estimated risk for {disease} "
        f"(approximate probability: {probability:.1f}%). "
        f"Key findings include: {marker_lines}. "
        f"Automated clinical rules noted: {rule_text}. "
        f"Suggested next steps: {' '.join(recommendations)} "
        "This is not a medical diagnosis. Please consult a licensed clinician for personalized care."
    )
