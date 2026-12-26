"""Paired evaluation on the local Phase 11B holdout."""
from pathlib import Path

import numpy as np
import pandas as pd

from services.learning import THRESHOLD

ROOT = Path(__file__).resolve().parents[1] / "models" / "phase11b"
CANDIDATES = ("ExtraTrees", "HistGB", "LightGBM", "Ridge")
MODELS = ("Persistence", "Reference", *CANDIDATES)
SCORES = ("score_Reference", "score_LightGBM", "score_Logistic", "score_Persistence")


def read_holdout(path):
    frame = pd.read_csv(path, index_col="target_date", parse_dates=["target_date"])
    if not frame.index.equals(pd.date_range("2023-01-01", "2025-12-31")):
        raise ValueError("Expected a complete, ordered test calendar")
    data = frame[["actual", *MODELS, *SCORES]].astype(float)
    if not np.isfinite(data.values).all() or (data < 0).any().any() or (data[list(SCORES)] > 1).any().any():
        raise ValueError("Invalid predictions")
    return data


def performance(frame):
    rows = []
    for name in MODELS:
        error = frame[name]-frame.actual
        high = frame.actual >= THRESHOLD
        rows.append({"Model": name, "MAE": error.abs().mean(),
                     "RMSE": np.sqrt((error**2).mean()), "Bias": error.mean(),
                     "High-flow MAE": error[high].abs().mean()})
    return pd.DataFrame(rows).set_index("Model").sort_values("MAE")


def flags(frame):
    observed = frame.actual >= THRESHOLD
    rules = {"Persistence": frame.Persistence >= THRESHOLD,
             "Reference": (frame.Reference >= THRESHOLD) | (frame.score_Reference >= .6),
             "ExtraTrees + LightGBM": (frame.ExtraTrees >= THRESHOLD) | (frame.score_LightGBM >= .6)}
    return observed, rules


def detection(frame):
    actual, rules = flags(frame)
    return pd.DataFrame([{"Rule": name, "Hits": (actual & rule).sum(),
                          "Missed": (actual & ~rule).sum(), "False flags": (~actual & rule).sum()}
                         for name, rule in rules.items()]).set_index("Rule")
