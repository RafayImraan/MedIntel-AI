from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

FEATURES = ["age", "hba1c", "ldl", "sbp", "dbp", "wbc", "hemoglobin"]
TARGET = "diabetes_risk"


class PredictionEngine:
    def __init__(self, model_dir: str = "./models"):
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self.model_path = self.model_dir / "risk_model.joblib"
        self.meta_path = self.model_dir / "model_meta.joblib"

        self.model: RandomForestClassifier | LogisticRegression | None = None
        self.model_type = "random_forest"
        self._load_or_train()

    def _generate_synthetic_dataset(self, n: int = 2000, seed: int = 42) -> pd.DataFrame:
        rng = np.random.default_rng(seed)
        age = rng.integers(20, 90, size=n)
        hba1c = rng.normal(5.8, 1.3, size=n).clip(3.8, 12)
        ldl = rng.normal(120, 35, size=n).clip(40, 260)
        sbp = rng.normal(128, 20, size=n).clip(85, 220)
        dbp = rng.normal(80, 12, size=n).clip(50, 130)
        wbc = rng.normal(7.2, 2.0, size=n).clip(2.5, 20)
        hemoglobin = rng.normal(13.5, 1.8, size=n).clip(7.5, 19)

        logits = (
            0.06 * (age - 45)
            + 1.3 * (hba1c - 5.7)
            + 0.015 * (ldl - 100)
            + 0.02 * (sbp - 120)
            + 0.02 * (wbc - 7)
            - 0.35 * (hemoglobin - 13)
            - 2.2
        )
        probs = 1 / (1 + np.exp(-logits))
        diabetes_risk = (rng.random(n) < probs).astype(int)

        return pd.DataFrame(
            {
                "age": age,
                "hba1c": hba1c,
                "ldl": ldl,
                "sbp": sbp,
                "dbp": dbp,
                "wbc": wbc,
                "hemoglobin": hemoglobin,
                TARGET: diabetes_risk,
            }
        )

    def _train_model(self):
        df = self._generate_synthetic_dataset()
        x = df[FEATURES]
        y = df[TARGET]

        x_train, x_test, y_train, y_test = train_test_split(
            x, y, test_size=0.2, random_state=42, stratify=y
        )

        model = RandomForestClassifier(n_estimators=250, random_state=42, class_weight="balanced")
        model.fit(x_train, y_train)

        auc = roc_auc_score(y_test, model.predict_proba(x_test)[:, 1])

        joblib.dump(model, self.model_path)
        joblib.dump({"auc": float(auc), "features": FEATURES, "target": TARGET}, self.meta_path)

        self.model = model

    def _load_or_train(self):
        if self.model_path.exists():
            self.model = joblib.load(self.model_path)
            return
        self._train_model()

    def predict(self, features: dict[str, float]) -> tuple[float, float, list[dict[str, Any]]]:
        if self.model is None:
            self._load_or_train()

        row_df = pd.DataFrame([{f: features.get(f, 0.0) for f in FEATURES}])
        proba = float(self.model.predict_proba(row_df)[0][1])

        importances = getattr(self.model, "feature_importances_", np.zeros(len(FEATURES)))
        ranked = sorted(
            [{"feature": feat, "importance": float(imp)} for feat, imp in zip(FEATURES, importances)],
            key=lambda x: x["importance"],
            reverse=True,
        )[:5]

        confidence = abs(proba - 0.5) * 2
        return proba * 100, confidence * 100, ranked

