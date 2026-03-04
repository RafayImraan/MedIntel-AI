from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.report import PatientReport


def _risk_category(value: float) -> str:
    if value < 35:
        return "Low"
    if value < 70:
        return "Moderate"
    return "High"


def _insert_patient_series(db: Session, patient_id: str, age: int, gender: str, snapshots: list[dict]) -> None:
    exists = db.query(PatientReport).filter(PatientReport.patient_id == patient_id).first()
    if exists:
        print(f"Seed already present for {patient_id}")
        return

    base_time = datetime.utcnow() - timedelta(days=35)
    for i, s in enumerate(snapshots):
        risk = float(s["risk"])
        item = PatientReport(
            patient_id=patient_id,
            source_file=f"seed_report_{patient_id}_{i+1}.txt",
            extracted_text="seed data",
            structured_entities={
                "patient_age": age,
                "gender": gender,
                "symptoms": s.get("symptoms", []),
                "diagnoses": s.get("diagnoses", []),
                "medications": s.get("medications", []),
                "biomarkers": [
                    {"name": "hba1c", "value": s["hba1c"], "unit": "%", "is_abnormal": s["hba1c"] > 5.6},
                    {"name": "ldl", "value": s["ldl"], "unit": "mg/dL", "is_abnormal": s["ldl"] > 99},
                    {"name": "sbp", "value": s["sbp"], "unit": "mmHg", "is_abnormal": s["sbp"] > 120},
                ],
            },
            abnormal_findings={"rules_triggered": [], "abnormal_biomarkers": []},
            prediction={
                "disease": "Diabetes/Cardiometabolic Risk",
                "risk_probability": risk,
                "risk_category": _risk_category(risk),
                "confidence": 74,
                "top_features": [],
            },
            summary=s.get("summary", "Seed timeline entry."),
            created_at=base_time + timedelta(days=7 * i),
        )
        db.add(item)


def seed_demo_patients() -> None:
    db: Session = SessionLocal()
    try:
        pt1 = [
            {"risk": 31.4, "hba1c": 5.7, "ldl": 98, "sbp": 122, "symptoms": ["fatigue"], "diagnoses": ["prediabetes"], "medications": ["metformin"]},
            {"risk": 39.2, "hba1c": 6.1, "ldl": 111, "sbp": 127, "symptoms": ["fatigue"], "diagnoses": ["prediabetes"], "medications": ["metformin"]},
            {"risk": 47.8, "hba1c": 6.4, "ldl": 124, "sbp": 132, "symptoms": ["fatigue", "thirst"], "diagnoses": ["diabetes"], "medications": ["metformin"]},
            {"risk": 58.5, "hba1c": 6.9, "ldl": 138, "sbp": 139, "symptoms": ["fatigue", "thirst"], "diagnoses": ["diabetes", "hypertension"], "medications": ["metformin", "atorvastatin"]},
            {"risk": 73.6, "hba1c": 7.8, "ldl": 162, "sbp": 151, "symptoms": ["fatigue", "thirst"], "diagnoses": ["diabetes", "hypertension"], "medications": ["metformin", "atorvastatin"]},
        ]

        pt2 = [
            {"risk": 79.1, "hba1c": 8.3, "ldl": 171, "sbp": 154, "symptoms": ["thirst"], "diagnoses": ["diabetes", "hypertension"], "medications": ["insulin", "atorvastatin"]},
            {"risk": 72.0, "hba1c": 7.9, "ldl": 160, "sbp": 147, "symptoms": ["thirst"], "diagnoses": ["diabetes", "hypertension"], "medications": ["insulin", "atorvastatin"]},
            {"risk": 66.3, "hba1c": 7.3, "ldl": 151, "sbp": 141, "symptoms": ["fatigue"], "diagnoses": ["diabetes"], "medications": ["insulin", "atorvastatin"]},
            {"risk": 57.4, "hba1c": 6.8, "ldl": 139, "sbp": 134, "symptoms": ["fatigue"], "diagnoses": ["diabetes"], "medications": ["metformin", "atorvastatin"]},
            {"risk": 48.9, "hba1c": 6.3, "ldl": 125, "sbp": 128, "symptoms": [], "diagnoses": ["diabetes"], "medications": ["metformin"]},
        ]

        _insert_patient_series(db, "pt-demo-001", 57, "male", pt1)
        _insert_patient_series(db, "pt-demo-002", 49, "female", pt2)
        db.commit()
        print("Demo seed inserted")
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo_patients()
