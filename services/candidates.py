"""Trusted local Phase 11B estimators and their native importance measures."""
import hashlib
import io
import os

import numpy as np
import pandas as pd

from services.comparison import ROOT, CANDIDATES
from services.learning import THRESHOLD, discharge, predictors

PIN = "bcbbab860df5cf162f0e70c9dd23550731c411bb4f670d5db02ee33a5814f175"
FILE = ROOT / "candidates.joblib"


def load():
    contents = FILE.read_bytes()
    expected = os.environ.get("FLOODAI_CANDIDATE_SHA256", PIN).lower()
    if hashlib.sha256(contents).hexdigest() != expected:
        raise ValueError("Unrecognized candidate bundle")
    import joblib

    bundle = joblib.load(io.BytesIO(contents))
    if (bundle["threshold"] != THRESHOLD or set(bundle["flow"]["fitted"]) != set(CANDIDATES)
            or bundle["flow"]["winner"] != "ExtraTrees" or bundle["event"]["winner"] != "LightGBM"):
        raise ValueError("Unexpected benchmark contract")
    return bundle


def importance(bundle, task, name):
    model = bundle[task]["fitted"][name]
    if name == "ExtraTrees":
        weights = model.feature_importances_
    elif name == "LightGBM":
        weights = model.booster_.feature_importance(importance_type="gain")
    else:
        raise ValueError("Unsupported importance measure")
    weights = pd.Series(weights, index=bundle["columns"], dtype=float)
    if not np.isfinite(weights).all() or weights.min() < 0 or weights.sum() <= 0:
        raise ValueError("Invalid importance")
    return (100*weights/weights.sum()).sort_values(ascending=False)


def estimates(bundle, rows):
    frame = pd.DataFrame([predictors(rows)])
    if list(frame.columns) != bundle["columns"] or not np.isfinite(frame.values).all():
        raise ValueError("Invalid predictors")
    flows = {name: float(discharge(model, frame)[0])
             for name, model in bundle["flow"]["fitted"].items()}
    score = float(bundle["event"]["fitted"]["LightGBM"].predict_proba(frame)[0, 1])
    if not np.isfinite(list(flows.values())).all() or not 0 <= score <= 1:
        raise ValueError("Invalid prediction")
    return flows, score
