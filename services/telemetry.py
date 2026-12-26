"""Open-Meteo daily model data. Never substitute demo values within a live series."""
import json
import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from http.client import HTTPException
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from services.basins import SITES

FLOOD = "https://flood-api.open-meteo.com/v1/flood"
WEATHER = "https://api.open-meteo.com/v1/forecast"
NPT = timezone(timedelta(hours=5, minutes=45))


@dataclass(frozen=True)
class Snapshot:
    fetched: datetime
    days: tuple[date, ...]
    flow: dict[str, tuple[float, ...]]
    rain: tuple[float, ...]
    low: float
    high: float
    soil: float | None

    @property
    def today(self):
        return self.days[-2]


def request(url, params):
    req = Request(url + "?" + urlencode(params), headers={"User-Agent": "FloodAI/1.0"})
    with urlopen(req, timeout=7) as response:
        return json.load(response)


def series(payload, field, unit, days, *, signed=False):
    if payload["daily_units"][field] != unit or payload["utc_offset_seconds"] != 0:
        raise ValueError("Unexpected units or time zone")
    daily = payload["daily"]
    values = dict(zip(daily["time"], daily[field], strict=True))
    if len(values) != len(daily["time"]):
        raise ValueError("Duplicate date")
    selected = tuple(values[d.isoformat()] for d in days)
    for v in selected:
        if type(v) not in (int, float) or not math.isfinite(v) or (not signed and v < 0):
            raise ValueError("Missing or invalid daily value")
    return selected


def fetch(get=request, now=None):
    now = now or datetime.now(timezone.utc)
    days = tuple(now.date() + timedelta(days=i) for i in range(-7, 2))
    common = dict(past_days=7, timezone="GMT")
    coords = list(SITES.values())
    rivers = get(FLOOD, dict(common, daily="river_discharge", forecast_days=2,
                             latitude=",".join(str(s[0]) for s in coords),
                             longitude=",".join(str(s[1]) for s in coords)))
    flow = {}
    for index, (name, item) in enumerate(zip(SITES, rivers, strict=True)):
        if item.get("location_id", 0) != index:
            raise ValueError("Unexpected site order")
        flow[name] = series(item, "river_discharge", "m³/s", days)
    lat, lon, *_ = SITES["Singati"]
    weather = get(WEATHER, dict(common, latitude=lat, longitude=lon, forecast_days=1,
                                daily="precipitation_sum,temperature_2m_max,temperature_2m_min",
                                hourly="soil_moisture_27_to_81cm"))
    rain = series(weather, "precipitation_sum", "mm", days[:-2])
    low, high = (series(weather, f"temperature_2m_{key}", "°C", days[-3:-2],
                        signed=True)[0] for key in ("min", "max"))
    if low > high:
        raise ValueError("Inconsistent temperatures")
    hourly = weather.get("hourly") or {}
    moisture = [v for t, v in zip(hourly.get("time", []),
                                   hourly.get("soil_moisture_27_to_81cm", []), strict=True)
                if t == days[-3].isoformat() + "T23:00" and v is not None and 0 <= v <= 1]
    return Snapshot(now, days, flow, rain, low, high, moisture[0]*100 if moisture else None)


def load():
    try:
        return fetch(), None
    except (OSError, HTTPException):
        return None, "Could not reach Open-Meteo."
    except (KeyError, ValueError, TypeError, AttributeError, OverflowError):
        return None, "Open-Meteo returned incomplete, outdated or inconsistent data."
