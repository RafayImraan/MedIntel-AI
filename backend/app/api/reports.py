import csv
from io import BytesIO, StringIO

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.report import PatientReport
from app.schemas.report import ReportCreate, ReportResponse

router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("", response_model=ReportResponse)
def create_report(payload: ReportCreate, db: Session = Depends(get_db)):
    item = PatientReport(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/{patient_id}")
def get_patient_reports(patient_id: str, db: Session = Depends(get_db)):
    rows = (
        db.query(PatientReport)
        .filter(PatientReport.patient_id == patient_id)
        .order_by(PatientReport.created_at.desc())
        .all()
    )
    return {"items": [ReportResponse.model_validate(r).model_dump() for r in rows]}


@router.get("/{patient_id}/timeline")
def get_patient_timeline(patient_id: str, db: Session = Depends(get_db)):
    rows = (
        db.query(PatientReport)
        .filter(PatientReport.patient_id == patient_id)
        .order_by(PatientReport.created_at.asc())
        .all()
    )

    timeline = []
    for row in rows:
        biomarker_map = {
            item["name"]: item["value"]
            for item in row.structured_entities.get("biomarkers", [])
        }
        timeline.append(
            {
                "report_id": row.id,
                "created_at": row.created_at,
                "risk_probability": row.prediction.get("risk_probability"),
                "risk_category": row.prediction.get("risk_category"),
                "hba1c": biomarker_map.get("hba1c"),
                "ldl": biomarker_map.get("ldl"),
                "sbp": biomarker_map.get("sbp"),
            }
        )

    return {"patient_id": patient_id, "timeline": timeline}


def _build_txt(row: PatientReport) -> bytes:
    body = (
        f"MedIntel AI Report Export\n"
        f"Report ID: {row.id}\n"
        f"Patient ID: {row.patient_id}\n"
        f"Created At: {row.created_at}\n\n"
        f"Prediction: {row.prediction}\n\n"
        f"Abnormal Findings: {row.abnormal_findings}\n\n"
        f"Summary:\n{row.summary}\n"
    )
    return body.encode("utf-8")


def _build_csv(row: PatientReport) -> bytes:
    out = StringIO()
    writer = csv.writer(out)
    writer.writerow(["report_id", "patient_id", "created_at", "risk_probability", "risk_category"])
    writer.writerow(
        [
            row.id,
            row.patient_id,
            row.created_at,
            row.prediction.get("risk_probability"),
            row.prediction.get("risk_category"),
        ]
    )
    writer.writerow([])
    writer.writerow(["biomarker", "value", "unit", "is_abnormal"])
    for item in row.structured_entities.get("biomarkers", []):
        writer.writerow([item.get("name"), item.get("value"), item.get("unit"), item.get("is_abnormal")])
    return out.getvalue().encode("utf-8")


def _build_pdf(row: PatientReport) -> bytes:
    stream = BytesIO()
    c = canvas.Canvas(stream, pagesize=letter)
    y = 760

    lines = [
        "MedIntel AI Report Export",
        f"Report ID: {row.id}",
        f"Patient ID: {row.patient_id}",
        f"Created At: {row.created_at}",
        f"Risk: {row.prediction.get('risk_probability')}% ({row.prediction.get('risk_category')})",
        "",
        "Summary:",
        row.summary,
    ]

    for line in lines:
        if y < 80:
            c.showPage()
            y = 760
        c.drawString(40, y, str(line)[:140])
        y -= 20

    c.save()
    return stream.getvalue()


@router.get("/export/{report_id}")
def export_report(
    report_id: int,
    format: str = Query("txt", pattern="^(txt|csv|pdf)$"),
    db: Session = Depends(get_db),
):
    row = db.query(PatientReport).filter(PatientReport.id == report_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Report not found")

    if format == "csv":
        payload = _build_csv(row)
        media = "text/csv"
    elif format == "pdf":
        payload = _build_pdf(row)
        media = "application/pdf"
    else:
        payload = _build_txt(row)
        media = "text/plain"

    return StreamingResponse(
        BytesIO(payload),
        media_type=media,
        headers={"Content-Disposition": f"attachment; filename=medintel_report_{report_id}.{format}"},
    )
