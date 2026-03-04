import os
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.core.config import get_settings
from app.services.parser_service import clean_text, extract_text

router = APIRouter(prefix="/upload", tags=["upload"])
settings = get_settings()


@router.post("")
async def upload_report(file: UploadFile = File(...)):
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename")

    ext = Path(file.filename).suffix.lower()
    if ext not in {".pdf", ".txt", ".md", ".csv"}:
        raise HTTPException(status_code=400, detail="Unsupported file format")

    save_path = Path(settings.upload_dir) / file.filename
    with save_path.open("wb") as out:
        out.write(await file.read())

    extracted_text = ""
    if ext in {".pdf", ".txt", ".md"}:
        extracted_text = clean_text(extract_text(str(save_path)))

    return {"file_path": str(save_path), "text_preview": extracted_text[:1000]}
