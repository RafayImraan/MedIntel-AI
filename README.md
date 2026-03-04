# MedIntel AI - Clinical Decision Intelligence Engine

Production-style AI platform for transforming unstructured medical reports into clinical insights, risk scores, explainable predictions, and patient-friendly summaries.

## 1) What It Does
- Ingests PDF/TXT/CSV medical report inputs
- Extracts structured entities: age, gender, biomarkers, symptoms, diagnoses, medications
- Detects abnormal findings with rule-based clinical logic
- Predicts disease risk via ML (Random Forest on synthetic clinical dataset)
- Explains predictions with SHAP-compatible feature impact
- Generates clear patient-facing summaries with safety disclaimer
- Stores reports in PostgreSQL for timeline tracking and trend analysis

## 2) Architecture

```mermaid
flowchart LR
  A[Frontend React Dashboard] --> B[FastAPI REST API]
  B --> C[Document Parser + Entity Extractor]
  B --> D[Abnormality Rule Engine]
  B --> E[ML Predictor]
  E --> F[Explainability Layer SHAP]
  B --> G[Summary Generator]
  B --> H[(PostgreSQL)]
```

## 3) Tech Stack
- Backend: FastAPI, SQLAlchemy, Alembic, scikit-learn, SHAP, Transformers (BioClinical NER fallback chain), spaCy, pandas, numpy
- Frontend: React + Vite + Recharts
- Database: PostgreSQL
- Infra: Docker Compose

## 4) Folder Structure
- `backend/app/api`: REST endpoints (`/upload`, `/extract`, `/predict`, `/summary`, `/reports`)
- `backend/app/services`: parsing, extraction, rules, ML, explainability, summary
- `backend/app/models`: SQLAlchemy models
- `frontend/src/pages`: Landing, Upload, Dashboard
- `frontend/src/components`: gauge, biomarker table, feature chart
- `sample_reports`: demo input reports

## 5) Quick Start (Docker)

```bash
docker compose up --build
```

Services:
- Backend: http://localhost:8000/docs
- Frontend: http://localhost:5173

Notes:
- Backend container runs migrations automatically: `alembic upgrade head`
- Frontend is built with Vite and served by Nginx
- One-command launcher (Docker if installed, otherwise local fallback):
  - `powershell -ExecutionPolicy Bypass -File scripts/start_demo.ps1`

## 6) Local Development

Backend:
```bash
cd backend
python -m venv .venv
. .venv/Scripts/activate  # Windows
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

Frontend:
```bash
cd frontend
npm install
npm run dev
```

Demo seed data:
```bash
cd backend
.venv\Scripts\python scripts\seed_demo.py
```

## 7) API Endpoints
- `POST /api/v1/upload`: upload PDF/TXT/CSV
- `POST /api/v1/extract`: entity extraction from text
- `POST /api/v1/predict`: risk prediction + explainability
- `POST /api/v1/summary`: patient-friendly summary
- `POST /api/v1/reports`: persist report result
- `GET /api/v1/reports/{patient_id}`: fetch report history
- `GET /api/v1/reports/{patient_id}/timeline`: multi-report trend timeline
- `GET /api/v1/reports/export/{report_id}?format=txt|csv|pdf`: export report artifact

## 8) Sample Input
Use `sample_reports/sample_report_1.txt`.

## 9) Model Notes
- Synthetic dataset generation uses clinically inspired feature distributions and risk logits.
- Classifier: `RandomForestClassifier`
- Output: probability (%), category, confidence, top features
- Explainability: SHAP (fallback to feature_importances if SHAP unavailable)
- Medical NER: Transformer-based biomedical NER path with robust fallback to spaCy + regex extraction

## 10) Demo Script (<3 minutes)
1. Open Upload page, upload sample report.
2. Show extracted biomarker table and abnormalities.
3. Show risk gauge and category.
4. Show feature-impact explanation chart.
5. Show patient-friendly summary and disclaimer.
6. Mention report persistence and timeline tracking.

## 11) Ethical & Safety Considerations
- This tool is decision support, not diagnosis.
- Patient summaries include explicit medical disclaimer.
- Data minimization and privacy-first architecture recommended for production:
  - encryption at rest
  - role-based access
  - audit trails
  - PHI tokenization

## 12) Future Roadmap
- Multi-disease models (CVD, CKD, sepsis)
- OCR enhancement for scanned PDFs
- FHIR integration with EHR systems
- Fine-tuned medical LLM for richer summaries
- Clinician feedback loop and active learning

## 13) SQL Database Connection
Default Postgres credentials in compose:
- Database: `medintel`
- User: `medintel`
- Password: `medintel`
- Host: `localhost`
- Port: `5432`

Using `psql`:
```bash
psql -h localhost -p 5432 -U medintel -d medintel
```

Useful SQL checks:
```sql
\dt
SELECT id, patient_id, created_at FROM patient_reports ORDER BY created_at DESC LIMIT 10;
SELECT patient_id, COUNT(*) AS reports FROM patient_reports GROUP BY patient_id;
```

App connection string:
```env
DATABASE_URL=postgresql+psycopg2://medintel:medintel@localhost:5432/medintel
```
