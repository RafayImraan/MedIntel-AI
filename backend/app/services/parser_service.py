import re
from pathlib import Path

import pandas as pd
from pypdf import PdfReader

try:
    import pytesseract
    from pdf2image import convert_from_path
except Exception:  # pragma: no cover
    pytesseract = None
    convert_from_path = None


BIOMARKER_PATTERNS = {
    "hba1c": r"(?:hba1c|a1c)\s*[:=]?\s*(\d+(?:\.\d+)?)\s*%",
    "ldl": r"(?:ldl)\s*[:=]?\s*(\d+(?:\.\d+)?)\s*mg\/dl",
    "wbc": r"(?:wbc)\s*[:=]?\s*(\d+(?:\.\d+)?)\s*(?:x10\^3\/u?l|k\/u?l)",
    "hemoglobin": r"(?:hemoglobin|hb)\s*[:=]?\s*(\d+(?:\.\d+)?)\s*g\/dl",
    "sbp": r"(?:systolic bp|sbp|bp)\s*[:=]?\s*(\d{2,3})(?:\/(\d{2,3}))?\s*mmhg",
}


def _ocr_fallback(pdf_path: str) -> str:
    if pytesseract is None or convert_from_path is None:
        return ""

    pages = convert_from_path(pdf_path)
    text_parts = [pytesseract.image_to_string(page) for page in pages]
    return "\n".join(text_parts)


def extract_text_from_pdf(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)
    text_parts: list[str] = []
    for page in reader.pages:
        text_parts.append(page.extract_text() or "")

    text = "\n".join(text_parts).strip()
    if text:
        return text

    return _ocr_fallback(pdf_path)


def extract_text_from_txt(file_path: str) -> str:
    return Path(file_path).read_text(encoding="utf-8", errors="ignore")


def extract_text(file_path: str) -> str:
    suffix = Path(file_path).suffix.lower()
    if suffix == ".pdf":
        return extract_text_from_pdf(file_path)
    if suffix in {".txt", ".md"}:
        return extract_text_from_txt(file_path)
    raise ValueError(f"Unsupported file type: {suffix}")


def clean_text(raw_text: str) -> str:
    normalized = re.sub(r"\s+", " ", raw_text).strip()
    return normalized


def parse_structured_csv(csv_path: str) -> pd.DataFrame:
    return pd.read_csv(csv_path)


def extract_biomarkers_with_regex(text: str) -> dict[str, float | tuple[float, float]]:
    out: dict[str, float | tuple[float, float]] = {}
    for name, pattern in BIOMARKER_PATTERNS.items():
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if not match:
            continue
        if name == "sbp" and match.group(2):
            out["sbp"] = float(match.group(1))
            out["dbp"] = float(match.group(2))
        else:
            out[name] = float(match.group(1))
    return out
