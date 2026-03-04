from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.extract import router as extract_router
from app.api.predict import router as predict_router
from app.api.reports import router as reports_router
from app.api.summary import router as summary_router
from app.api.upload import router as upload_router
from app.core.config import get_settings
from app.db.session import Base, engine

settings = get_settings()

app = FastAPI(title=settings.app_name, version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": settings.app_name}


app.include_router(upload_router, prefix=settings.api_prefix)
app.include_router(extract_router, prefix=settings.api_prefix)
app.include_router(predict_router, prefix=settings.api_prefix)
app.include_router(summary_router, prefix=settings.api_prefix)
app.include_router(reports_router, prefix=settings.api_prefix)
