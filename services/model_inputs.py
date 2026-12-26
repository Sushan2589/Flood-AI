"""Daily inputs on the reference grid, independent of the dashboard and demo."""
from dataclasses import dataclass
from datetime import date, timedelta
from math import isfinite

from services.telemetry import FLOOD, WEATHER, request, series

# Exact request points. Order is also the order of the Open-Meteo response.
POINTS = {
    "glacier": (27.8617, 86.4769),
    "upper": (27.8442, 86.2205),
    "main": (27.7314, 86.1628),
    "lower": (27.5250, 86.0750),
}
WEATHER_UNITS = {
    "precipitation_sum": "mm", "precipitation_hours": "h",
    "temperature_2m_max": "°C", "temperature_2m_min": "°C",
    "snowfall_sum": "cm", "shortwave_radiation_sum": "MJ/m²",
}
SOIL = "soil_moisture_27_to_81cm"


@dataclass(frozen=True)
class Day:
    day: date
    glacier: float
    upper: float
    main: float
    lower: float
    rain: float
    hours: float
    high: float
    low: float
    snow: float
    solar: float
    moisture: float


def history(today, count=7, get=request):
    """Return complete UTC days through yesterday with no synthetic fills."""
    if not 7 <= count <= 92:
        raise ValueError("Expected 7–92 daily rows")
    days = [today-timedelta(days=n) for n in range(count, 0, -1)]
    return collect(days, dict(past_days=count, forecast_days=1, timezone="GMT"), get)


def collect(days, common, get):
    """Normalize live and archived daily series using the same checks."""

    lat, lon = zip(*POINTS.values())
    rivers = get(FLOOD, dict(common, latitude=",".join(map(str, lat)),
                             longitude=",".join(map(str, lon)), daily="river_discharge"))
    columns = []
    for index, (point, river) in enumerate(zip(POINTS.values(), rivers, strict=True)):
        if river.get("location_id", 0) != index:
            raise ValueError("Unexpected river order")
        for axis, target in zip(("latitude", "longitude"), point):
            if not abs(river[axis] - target) <= .05:
                raise ValueError("Unexpected river grid cell")
        columns.append(series(river, "river_discharge", "m³/s", days))

    lat, lon = POINTS["main"]
    weather = get(WEATHER, dict(common, latitude=lat, longitude=lon,
                                daily=",".join(WEATHER_UNITS), hourly=SOIL))
    for field, unit in WEATHER_UNITS.items():
        columns.append(series(weather, field, unit, days, signed=field.startswith("temperature")))
    if weather["hourly_units"][SOIL] != "m³/m³":
        raise ValueError("Unexpected moisture unit")
    hourly = weather["hourly"]
    soil = dict(zip(hourly["time"], hourly[SOIL], strict=True))
    if len(soil) != len(hourly["time"]):
        raise ValueError("Duplicate soil timestamp")
    result = []
    for day, *values in zip(days, *columns, strict=True):
        moisture = soil[f"{day}T23:00"]
        if type(moisture) not in (int, float) or not isfinite(moisture) or not 0 <= moisture <= 1:
            raise ValueError("Invalid moisture")
        row = Day(day, *values, moisture)
        if row.hours > 24 or row.high < row.low:
            raise ValueError("Invalid daily weather")
        result.append(row)
    return result
