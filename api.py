"""Read-only research API. Run with python -m uvicorn api:app."""
from enum import Enum
from datetime import datetime, timezone
import logging
from pathlib import Path
from threading import Lock

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from services import bundles, hydro, stack

log = logging.getLogger("uvicorn.error")
app = FastAPI(title="Flood AI", version="1.0", description=(
    "Experimental daily estimates in UTC. All discharge values use m³/s. "
    "No official alerts, calibrated probabilities or delivery mechanisms."))
cache = {}
locks = {k: Lock() for k in bundles.PINS}


def model(basin):
    if basin not in bundles.PINS:
        raise HTTPException(404, "Unknown basin")
    try:
        return bundles.load(basin)
    except Exception as exc:
        log.exception("Model unavailable for %s", basin)
        raise HTTPException(503, "Trusted bundle unavailable. Check FLOODAI_MODEL_DIR and version.") from exc


@app.get("/api/basins")
def basins():
    """Configured model identifiers. Use health to test actual loadability."""
    return list(bundles.PINS)


@app.get("/api/health")
def health():
    """Local file presence and last successful data retrieval. No external requests."""
    return {"delivery": False, "models": {k: {"installed": bundles.path_for(k).is_file(),
            "last_success": cache[k]["retrieved"] if k in cache else None} for k in bundles.PINS}}


@app.get("/api/{basin}/health")
def check(basin: str):
    """Verify digest and deserialize the model without contacting the data provider."""
    b = model(basin)
    return {"loaded": True, "features": len(b["feature_cols"]), "members": b["model_order"]}


def evaluate(b, raw):
    frame = hydro.engineer(b, raw)
    today = frame.iloc[-1]
    q, lo, hi, members = stack.predict(b, frame)
    ridge = b["meta_ridge"]
    weights = {k: float(v) for k, v in zip(b["model_order"], ridge.coef_.reshape(-1), strict=True)}
    limits = b["thresholds"]
    watch, danger = limits["warning_m3s"], limits["danger_m3s"]
    level = "danger" if q[-1] >= danger else "watch" if q[-1] >= watch else "below watch"
    sites = hydro.locations(b["basin_config"])
    history = [{"date": str(day.date()), **row.to_dict()} for day, row in raw.iterrows()]
    y = frame.q_target.values[1:]
    return dict(
        observations=history[-1], history=history,
        sites=[dict(name=p["name"], lat=p["lat"], lon=p["lon"], field=k)
               for k, p in sites.items()],
        forecast=dict(discharge=q[-1], persistence=today.q_target,
                      weights=weights, intercept=float(ridge.intercept_),
                      members={k: float(v[-1]) for k, v in members.items()},
                      feature_count=len(frame.columns), melt_index=today.glacier_melt_index,
                      saturation=today.soil_sat_pct, change=today.q_target_vel,
                      acceleration=today.q_target_acc, basin_rain=today.rain_basin_today),
        uncertainty=dict(lower=lo[-1] if lo[-1] <= hi[-1] else None,
                         upper=hi[-1] if lo[-1] <= hi[-1] else None, calibrated=False,
                         recent_hits=int(((lo[:-1] <= y) & (y <= hi[:-1])).sum()), days=len(y)),
        anomalies=dict(upstream_change=today.q_upstream_vel, cutoff=limits["upstream_delta_p99"],
                       surge=bool(today.q_upstream_vel > limits["upstream_delta_p99"])),
        risk=dict(level=level, watch=watch, danger=danger, probability=None),
        warnings=dict(official=False, delivery=False, status="Research only", scenario=level))


@app.get("/api/{basin}")
def snapshot(basin: str):
    """One consistent UTC snapshot with model locations, source, daily history and inference."""
    if basin not in bundles.PINS:
        raise HTTPException(404, "Unknown basin")
    with locks[basin]:
        now = datetime.now(timezone.utc)
        last = cache.get(basin)
        if last and last["target"] == now.date() and 0 <= (now-last["retrieved"]).total_seconds() < 1800:
            return last
        with bundles.LOCK:
            return _calculate(basin, now)


def _calculate(basin, now):
    b = model(basin)
    try:
        raw = hydro.collect(b, now.date())
    except Exception as exc:
        log.exception("Environmental data unavailable for %s", basin)
        raise HTTPException(502, "Incomplete environmental data. Retry later.") from exc
    try:
        result = evaluate(b, raw)
    except Exception as exc:
        log.exception("Inference failed for %s", basin)
        raise HTTPException(503, "Forecast unavailable. Check model schema and runtime.") from exc
    result.update(basin=basin, target=now.date(), retrieved=now, units="m³/s",
                  source="Open-Meteo / GloFAS", experimental=True)
    cache[basin] = result
    return result


class Section(str, Enum):
    observations = "observations"
    history = "history"
    forecast = "forecast"
    uncertainty = "uncertainty"
    risk = "risk"
    anomalies = "anomalies"
    warnings = "warnings"


@app.get("/api/{basin}/{section}")
def detail(basin: str, section: Section):
    """Select part of a snapshot while retaining units, dates and source."""
    data = snapshot(basin)
    return {k: data[k] for k in ("basin", "target", "retrieved", "units", "source",
                                  "experimental", section.value)}


site = Path(__file__).parent / "site"
if site.is_dir():
    app.mount("/", StaticFiles(directory=site, html=True), name="site")
