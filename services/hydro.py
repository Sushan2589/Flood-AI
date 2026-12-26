"""Experimental multi-basin adapter. Inputs stop at the last complete UTC day."""
from datetime import timedelta

import numpy as np
import pandas as pd

from services.telemetry import FLOOD, WEATHER, request, series

FIELDS = {"rain_sum": "mm", "snowfall_sum": "cm", "precipitation_hours": "h",
          "temperature_2m_max": "°C", "temperature_2m_min": "°C",
          "shortwave_radiation_sum": "MJ/m²"}
SOIL = "soil_moisture_0_to_7cm"


def locations(config):
    return {("q_target" if i == 0 else "q_" + s["name"]): s
            for i, s in enumerate(config["snapped_points"])}


def grouped(get, url, points, **params):
    data = get(url, dict(params, past_days=45, forecast_days=1,
                             timezone="GMT", latitude=",".join(str(p["lat"]) for p in points),
                             longitude=",".join(str(p["lon"]) for p in points)))
    for i, (p, row) in enumerate(zip(points, data, strict=True)):
        if row.get("location_id", 0) != i or any(
                abs(row[k]-p[k[:3]]) > (.05 if url == FLOOD else .3)
                for k in ("latitude", "longitude")):
            raise ValueError("Unexpected grid coordinates or order")
        yield row


def collect(b, today, get=request):
    cfg = b["basin_config"]
    dates = [today-timedelta(days=i) for i in range(45, 0, -1)]
    sites = locations(cfg)
    data = {}
    rivers = grouped(get, FLOOD, list(sites.values()), daily="river_discharge")
    for name, row in zip(sites, rivers, strict=True):
        data[name] = series(row, "river_discharge", "m³/s", dates)
    regions = ["valley", "glacier"]
    weather = grouped(get, WEATHER, [cfg["target"], cfg["glacier"]],
                      daily=",".join(FIELDS), hourly=SOIL)
    for zone, row in zip(regions, weather, strict=True):
        for col, unit in FIELDS.items():
            data[zone+"_"+col] = series(row, col, unit, dates, signed=col.startswith("temp"))
        if zone == "valley":
            h = row["hourly"]
            soil = dict(zip(h["time"], h[SOIL], strict=True))
            if len(soil) != len(h["time"]) or row["hourly_units"][SOIL] != "m³/m³":
                raise ValueError("Invalid soil series")
            data["soil"] = [np.mean([soil[f"{d}T{i:02}:00"] for i in range(24)]) for d in dates]
    return pd.DataFrame(data, index=pd.DatetimeIndex(dates), dtype=float)


def engineer(b, raw):
    if len(raw) < 30 or not raw.index.equals(pd.date_range(raw.index[0], periods=len(raw))):
        raise ValueError("Expected consecutive daily inputs")
    if not np.isfinite(raw.values).all() or not raw.soil.between(0, 1).all():
        raise ValueError("Invalid environmental values")
    for col in raw:
        if "temperature" not in col and (raw[col] < 0).any():
            raise ValueError("Negative measurement")
    d = dict(raw.items())
    t = b["thresholds"]
    sat = ((raw.soil-t["soil_min_train"])/(t["soil_max_train"]-t["soil_min_train"])).clip(0, 1)
    d.update(soil_sat_pct=sat*100, soil_sat_vel=sat.diff()*100)
    q = raw.q_target
    ups = list(locations(b["basin_config"]))[1:]
    total = raw[ups].sum(axis=1)
    for n in (1, 2, 3, 5, 7):
        d[f"q_target_lag{n}"] = q.shift(n)
    for name, s in (("q_target", q), ("q_upstream", total)):
        d[name+"_vel"] = s.diff()
        d[name+"_acc"] = s.diff().diff()
    d.update(q_target_pct1=q.diff()/q.shift().clip(lower=.01), q_target_log=np.log1p(q),
             q_upstream_sum=total, q_upstream_sum_lag1=total.shift(),
             q_upstream_to_target=total/q.clip(lower=.01))
    for n in (3, 7, 14, 30):
        w = q.rolling(n)
        for stat in ("mean", "max", "std"):
            d[f"q_target_{stat}_{n}d"] = getattr(w, stat)()
        if n in (7, 30):
            d[f"q_target_ratio_{n}d"] = q/w.mean().clip(lower=.01)
    for name in ups:
        s = raw[name]
        for k, v in dict(lag1=s.shift(), lag2=s.shift(2), vel=s.diff(),
                         pct1=s.diff()/s.shift().clip(lower=.01), mean_3d=s.rolling(3).mean(),
                         share=s/total.clip(lower=.01)).items():
            d[name+"_"+k] = v
    rain = d["rain_basin_today"] = .6*raw.valley_rain_sum+.4*raw.glacier_rain_sum
    d["api_decay"] = rain.ewm(alpha=.2, adjust=False).mean()
    d["valley_rain_intensity"] = raw.valley_rain_sum/raw.valley_precipitation_hours.clip(lower=1)
    for n in (3, 7, 14):
        for z, s in (("valley", raw.valley_rain_sum), ("glacier", raw.glacier_rain_sum), ("basin", rain)):
            d[f"{z}_rain_{n}d"] = s.rolling(n).sum()
    for n in (1, 3, 7):
        d[f"runoff_pot_{n}d"] = rain.rolling(n).sum()*sat
    for z in ("glacier", "valley"):
        hi, lo = raw[z+"_temperature_2m_max"], raw[z+"_temperature_2m_min"]
        if (hi < lo).any() or (raw[z+"_precipitation_hours"] > 24).any():
            raise ValueError("Inconsistent weather")
        d[z+"_temp_mean"] = (hi+lo)/2
    pos = d["glacier_pos_deg"] = raw.glacier_temperature_2m_max.clip(lower=0)
    melt = d["glacier_melt_index"] = pos*raw.glacier_shortwave_radiation_sum
    for n in (3, 7):
        d[f"glacier_melt_{n}d"] = melt.rolling(n).mean()
    d["rain_on_glacier"] = raw.glacier_rain_sum*pos
    for n in (7, 30):
        d[f"glacier_snow_{n}d"] = raw.glacier_snowfall_sum.rolling(n).sum()
    phase = raw.index.dayofyear*2*np.pi/365.25
    d.update(month=raw.index.month, doy_sin=np.sin(phase), doy_cos=np.cos(phase),
             is_monsoon=raw.index.month.isin([6, 7, 8, 9]))
    frame = pd.DataFrame(d, index=raw.index)[b["feature_cols"]].iloc[29:].astype(float)
    if not np.isfinite(frame.values).all():
        raise ValueError("Invalid feature matrix")
    return frame
