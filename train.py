"""Select on validation dates only and refit all candidates before testing."""
import hashlib
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from download_history import CACHE, YEARS, archive
from services.learning import TEST, THRESHOLD, discharge, masks, samples

OUTPUT = Path(__file__).resolve().parent / "models" / "phase11b"
SEED = 2026


def candidates():
    from lightgbm import LGBMClassifier, LGBMRegressor
    options = dict(n_estimators=180, learning_rate=.04, num_leaves=15,
                   min_child_samples=40, random_state=SEED, n_jobs=2, verbosity=-1)
    regressors = {
        "Ridge": make_pipeline(StandardScaler(), Ridge(alpha=100)),
        "ExtraTrees": ExtraTreesRegressor(n_estimators=120, min_samples_leaf=8,
                                           random_state=SEED, n_jobs=2),
        "HistGB": HistGradientBoostingRegressor(loss="absolute_error", max_iter=150,
                    max_leaf_nodes=15, learning_rate=.05, early_stopping=False, random_state=SEED),
        "LightGBM": LGBMRegressor(objective="regression_l1", **options),
    }
    classifiers = {
        "Logistic": make_pipeline(StandardScaler(), LogisticRegression(C=.1, solver="liblinear", random_state=SEED, max_iter=1000)),
        "LightGBM": LGBMClassifier(**options),
    }
    return regressors, classifiers


def archive_id():
    digest = hashlib.sha256()
    for year in YEARS:
        digest.update((CACHE / f"{year}.csv").read_bytes())
    return digest.hexdigest()


def train(x, y):
    train_mask, val, _ = masks(x.index)
    refit = x.index < TEST-pd.Timedelta(days=1)
    models = {}
    for task, choices in zip(("flow", "event"), candidates()):
        target = y-x.main if task == "flow" else (y >= THRESHOLD).astype(int)
        scores = {}
        for name, estimator in choices.items():
            estimator.fit(x[train_mask], target[train_mask])
            if task == "flow":
                scores[name] = float(np.mean(abs(y[val]-discharge(estimator, x[val]))))
            else:
                score = estimator.predict_proba(x[val])[:, 1]
                scores[name] = float(np.mean((target[val]-score)**2))
        winner = min(scores, key=scores.get)
        print(task, scores, "selected", winner, flush=True)
        # Refit every family on the same pre-test data for paired comparisons.
        for model in choices.values():
            model.fit(x[refit], target[refit])
        models[task] = dict(winner=winner, validation=scores, fitted=choices)
    return models


def fit_archive():
    x, y = samples(archive())
    print("train, validation, test dates", [int(mask.sum()) for mask in masks(x.index)])
    with threadpool_limits(limits=2):
        bundle = train(x, y)
    bundle.update(archive=archive_id(), columns=list(x.columns), threshold=THRESHOLD)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, OUTPUT/"candidates.joblib", compress=3)

    return bundle


if __name__ == "__main__":
    fit_archive()
