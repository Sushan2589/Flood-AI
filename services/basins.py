"""DHM location metadata. A river group can contain several monitoring sites."""
from dataclasses import dataclass


@dataclass(frozen=True)
class River:
    primary: str
    sites: dict[str, tuple[float, float, str, str]]
    model_site: str | None = None


SITES = {
    "Gongar": (27.820186, 86.226, "Gongar/Jagat · River station", "hms-Single/120"),
    "Singati": (27.756831, 86.193569, "Singati · Rainfall station", "rainfallSingle/114"),
    "Busti": (27.6361, 86.0846, "Busti · River station", "hms-Single/106"),
}


RIVERS = {
    "Tamakoshi": River("Singati", SITES, model_site="Singati"),
}


def site_index():
    return {site: river for river, config in RIVERS.items() for site in config.sites}
