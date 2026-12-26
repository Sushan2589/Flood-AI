"""Batched river queries independent of the Singati weather and model pipeline."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from http.client import HTTPException

from services.basins import RIVERS, site_index
from services.telemetry import FLOOD, request, series


# Fixed candidate cells from a 3x3 neighborhood inspection. See DATA.md.
GRID = {
    "Chatara": (26.875, 87.125),
    "Chisapani": (28.675, 81.225),
    "Devghat": (27.725, 84.375),
    "Khokana": (27.625, 85.225),
}


@dataclass
class Network:
    fetched: datetime
    flow: dict[str, tuple[float, ...]]
    grid: dict[str, tuple[float, float]]
    fictional: bool = False

    @property
    def days(self):
        return tuple(self.fetched.date() + timedelta(days=i) for i in range(-7, 2))


def fetch(get=request, now=None):
    network = Network(now or datetime.now(timezone.utc), {}, {})
    sites = site_index()
    coords = [GRID.get(s, RIVERS[r].sites[s][:2]) for s, r in sites.items()]
    payload = get(FLOOD, dict(latitude=",".join(str(c[0]) for c in coords),
                              longitude=",".join(str(c[1]) for c in coords),
                              daily="river_discharge", past_days=7, forecast_days=2, timezone="GMT"))
    for i, (site, item) in enumerate(zip(sites, payload, strict=True)):
        if item.get("location_id", 0) != i:
            raise ValueError("Unexpected location order")
        try:
            lat, lon = item["latitude"], item["longitude"]
            if not all(abs(x-y) <= .026 for x, y in zip((lat, lon), coords[i])):
                continue
            network.flow[site] = series(item, "river_discharge", "m³/s", network.days)
            network.grid[site] = (lat, lon)
        except (KeyError, TypeError, ValueError, OverflowError):
            continue
    if not network.flow:
        raise ValueError("No complete sites")
    return network


def demo():
    return Network(datetime(2026, 7, 18, tzinfo=timezone.utc), {
        "Gongar": (191, 206, 224, 218, 235, 257, 272, 280, 295),
        "Singati": (238, 258, 282, 304, 351, 375, 402, 420, 475),
        "Busti": (259, 290, 319, 355, 390, 437, 464, 465, 496),
        "Chatara": (4140, 4021, 3983, 4100, 4200, 4300, 4500, 4710, 4880),
        "Chisapani": (2980, 3100, 3260, 3390, 3220, 3090, 2920, 2810, 2770),
        "Devghat": (2600, 2510, 2490, 2470, 2700, 2750, 2880, 2900, 2900),
        "Khokana": (44, 60, 59, 63, 90, 79, 68, 52, 48),
        "Kusum": (312, 340, 365, 387, 390, 392, 402, 412, 439),
    }, {}, True)


def load():
    try:
        return fetch()
    except (OSError, HTTPException, AttributeError, TypeError, ValueError, OverflowError):
        return demo()
