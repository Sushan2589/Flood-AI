"""Optional local reference ensemble. No alerts and no demo-data substitution."""
import hashlib
import io
from dataclasses import dataclass
from pathlib import Path

from services.features import features

ROOT = Path(__file__).resolve().parents[1]
FILENAME = "tamakoshi_ultimate_model.joblib"
DIGEST = "62e8c53d4fe2ce7dd6c2de81d40cac02dffc5644ac6dae84a25144dbb9bbf15f"


def artifact():
    for directory in ("models", "Reference Project"):
        candidate = ROOT / directory / FILENAME
        if candidate.is_file():
            return candidate
    raise FileNotFoundError("Reference bundle missing")


def load():
    # Joblib can execute code. Only open the reviewed local bytes, never a user upload.
    raw = artifact().read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected model digest")
    import joblib

    return joblib.load(io.BytesIO(raw))


@dataclass(frozen=True)
class Prediction:
    flow: float
    lower: float
    upper: float
    score: float
    threshold: float
    members: dict[str, float]


def predict(bundle, windows):
    import numpy as np
    import pandas as pd
    from threadpoolctl import threadpool_limits

    records = [features(window) for window in windows]
    columns = list(bundle["features"])
    names = list(bundle["model_names"])
    if len(columns) != 58 or set(columns) != set(records[0]):
        raise ValueError("Unexpected feature schema")
    if len(set(names)) != 6 or len(names) != 6 or set(names) != set(bundle["base_models"]):
        raise ValueError("Unexpected base learners")
    frame = pd.DataFrame(records, columns=columns, dtype=float)
    if not np.isfinite(frame.to_numpy()).all():
        raise ValueError("Invalid input")
    baseline = frame["q_main"].to_numpy()

    def vector(values):
        values = np.asarray(values, dtype=float).reshape(-1)
        if values.shape != baseline.shape or not np.isfinite(values).all():
            raise ValueError("Invalid output")
        return values

    def restore(model):
        return np.maximum(0, baseline + vector(model.predict(frame)))

    with threadpool_limits(limits=1):
        estimates = np.column_stack([restore(bundle["base_models"][key]) for key in names])
        change = vector(bundle["meta_learner"].predict(estimates-baseline[:, None]))
        central = np.maximum(0, baseline + change)
        lower = restore(bundle["q_low_model"])
        upper = np.maximum(central, restore(bundle["q_high_model"]))
        classifier = bundle["flood_clf"]
        if list(classifier.classes_) != [0, 1]:
            raise ValueError("Unexpected classes")
        scores = vector(classifier.predict_proba(frame)[:, 1])

    threshold = float(bundle["threshold"])
    if not np.isfinite(threshold) or threshold <= 0 or np.any((scores < 0) | (scores > 1)):
        raise ValueError("Invalid classifier or threshold")
    return [Prediction(float(central[i]), float(lower[i]), float(upper[i]),
                       float(scores[i]), threshold, dict(zip(names, map(float, row))))
            for i, row in enumerate(estimates)]
