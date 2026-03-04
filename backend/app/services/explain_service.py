from typing import Any

import numpy as np

from app.services.ml_service import FEATURES, PredictionEngine

try:
    import shap
except Exception:  # pragma: no cover
    shap = None


def explain_prediction(engine: PredictionEngine, feature_map: dict[str, float]) -> dict[str, Any]:
    row = np.array([[feature_map.get(f, 0.0) for f in FEATURES]])

    if shap is None or engine.model is None:
        return {
            "method": "feature_importance",
            "values": [
                {"feature": item["feature"], "impact": item["importance"]}
                for item in sorted(
                    [
                        {"feature": f, "importance": float(v)}
                        for f, v in zip(FEATURES, getattr(engine.model, "feature_importances_", np.zeros(len(FEATURES))))
                    ],
                    key=lambda x: x["importance"],
                    reverse=True,
                )
            ],
        }

    explainer = shap.TreeExplainer(engine.model)
    shap_values = explainer.shap_values(row)

    # SHAP output differs across versions and model backends.
    if isinstance(shap_values, list):
        class_values = np.asarray(shap_values[-1])[0]
    else:
        arr = np.asarray(shap_values)
        if arr.ndim == 3:
            # Shape commonly: (samples, features, classes)
            class_values = arr[0, :, -1]
        elif arr.ndim == 2:
            class_values = arr[0]
        else:
            class_values = arr.reshape(-1)

    ranked = sorted(
        [{"feature": f, "impact": float(v)} for f, v in zip(FEATURES, class_values)],
        key=lambda x: abs(x["impact"]),
        reverse=True,
    )

    return {"method": "shap", "values": ranked}
