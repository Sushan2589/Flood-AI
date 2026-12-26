"""Paired next-day replay. Refit from the cached annual inputs, never load arbitrary files."""
import json

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from download_history import archive
from services.ensemble import load, predict
from services.learning import THRESHOLD, discharge, masks, samples
from train import OUTPUT, SEED, archive_id, fit_archive


def flow_stats(actual, estimate):
    error = estimate-actual
    high = actual >= THRESHOLD
    return dict(mae=float(np.abs(error).mean()), rmse=float(np.sqrt(np.mean(error**2))),
                bias=float(error.mean()), peak_day_mae=float(np.abs(error[high]).mean()) if high.any() else None)


def flag_stats(actual, flags):
    hit = int((actual & flags).sum())
    return dict(hits=hit, missed=int((actual & ~flags).sum()),
                false_flags=int((~actual & flags).sum()))


def paired_interval(delta):
    """Circular 28-day moving-block resampling of paired absolute error differences."""
    rng = np.random.default_rng(SEED)
    starts = rng.integers(len(delta), size=(3000, (len(delta)+27)//28))
    indices = ((starts[:, :, None]+np.arange(28)) % len(delta)).reshape(len(starts), -1)
    draws = delta[indices[:, :len(delta)]].mean(axis=1)
    return np.quantile(draws, [.025, .975]).tolist()


def compare(bundle):
    rows = archive()
    x, y = samples(rows)
    test = masks(x.index)[2]
    x, y = x[test], y[test].to_numpy()
    if bundle["archive"] != archive_id() or list(x.columns) != bundle["columns"]:
        raise ValueError("Training inputs changed")
    by_date = {r.day: i for i, r in enumerate(rows)}
    windows = [rows[by_date[d]-7:by_date[d]] for d in x.index]
    ref = predict(load(), windows)
    if not all(np.isclose(p.threshold, THRESHOLD) for p in ref):
        raise ValueError("Reference threshold changed")

    flow = {"Persistence": x.main.to_numpy(), "Reference": np.array([p.flow for p in ref])}
    event = y >= THRESHOLD
    scores = {"Persistence": (flow["Persistence"] >= THRESHOLD).astype(float),
              "Reference": np.array([p.score for p in ref])}
    for name, model in bundle["flow"]["fitted"].items():
        flow[name] = discharge(model, x)
    for name, model in bundle["event"]["fitted"].items():
        scores[name] = model.predict_proba(x)[:, 1]
    if not all(np.isfinite(v).all() and len(v) == len(y) for v in [*flow.values(), *scores.values()]):
        raise ValueError("Invalid prediction")
    best = bundle["flow"]["winner"]
    classifier = bundle["event"]["winner"]
    combined = {"Persistence": scores["Persistence"].astype(bool),
                "Reference": (flow["Reference"] >= THRESHOLD) | (scores["Reference"] >= .60),
                "Candidate": (flow[best] >= THRESHOLD) | (scores[classifier] >= .60)}
    report = dict(archive=bundle["archive"], n=len(y), exceedances=int(event.sum()),
                  start=str(x.index[0]), end=str(x.index[-1]), selected=[best, classifier],
                  flow={k: flow_stats(y, v) for k, v in flow.items()},
                  brier={k: float(np.mean((v-event)**2)) for k, v in scores.items()},
                  flags={k: flag_stats(event, v) for k, v in combined.items()})
    report["paired_mae_delta_95"] = {
        k: paired_interval(abs(flow[best]-y)-abs(flow[k]-y)) for k in ("Persistence", "Reference")
    }
    frame = pd.DataFrame({"actual": y, **flow, **{"score_"+k: v for k,v in scores.items()}},
                         index=pd.to_datetime(x.index))
    frame.to_csv(OUTPUT/"holdout.csv", index_label="target_date")
    report["annual_mae"] = {
        str(year): {k: float(abs(group[k]-group.actual).mean()) for k in flow}
        for year, group in frame.groupby(frame.index.year)
    }
    return report


if __name__ == "__main__":
    trained = fit_archive()
    with threadpool_limits(limits=2):
        results = compare(trained)
    text = json.dumps(results, indent=2, allow_nan=False)
    (OUTPUT/"metrics.json").write_text(text, encoding="utf8")
    print(text)
