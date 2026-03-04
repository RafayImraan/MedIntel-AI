import pandas as pd
import numpy as np


rng = np.random.default_rng(42)
n = 500

records = pd.DataFrame(
    {
        "age": rng.integers(20, 88, size=n),
        "hba1c": rng.normal(5.9, 1.2, size=n).clip(3.8, 12),
        "ldl": rng.normal(120, 30, size=n).clip(45, 260),
        "sbp": rng.normal(126, 18, size=n).clip(90, 220),
        "dbp": rng.normal(79, 10, size=n).clip(52, 130),
        "wbc": rng.normal(7.1, 1.8, size=n).clip(2.5, 20),
        "hemoglobin": rng.normal(13.3, 1.7, size=n).clip(7.5, 19),
    }
)

records.to_csv("backend/data/synthetic_labs.csv", index=False)
print("saved backend/data/synthetic_labs.csv")
