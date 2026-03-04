from fastapi import APIRouter
from pydantic import BaseModel

from app.services.abnormality_service import classify_risk, detect_abnormalities
from app.services.explain_service import explain_prediction
from app.services.ml_service import PredictionEngine
from app.utils.transformers import build_feature_map

router = APIRouter(prefix="/predict", tags=["predict"])
engine = PredictionEngine()


class PredictRequest(BaseModel):
    structured_entities: dict


@router.post("")
def predict(req: PredictRequest):
    abnormal_findings = detect_abnormalities(req.structured_entities)
    feature_map = build_feature_map(req.structured_entities)
    probability, confidence, top_features = engine.predict(feature_map)
    explanation = explain_prediction(engine, feature_map)

    prediction = {
        "disease": "Diabetes/Cardiometabolic Risk",
        "risk_probability": probability,
        "risk_category": classify_risk(probability),
        "confidence": confidence,
        "top_features": top_features,
    }

    return {
        "prediction": prediction,
        "abnormal_findings": abnormal_findings,
        "explanation": explanation,
    }
