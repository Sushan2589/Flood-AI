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


def single(site, lat, lon, record):
    return River(site, {site: (lat, lon, f"{site} · River station", f"hms-Single/{record}")})


RIVERS = {
    "Tamakoshi": River("Singati", SITES, model_site="Singati"),
    "Saptakoshi": single("Chatara", 26.855192, 87.152283, 111),
    "Karnali": single("Chisapani", 28.65305556, 81.28694444, 35),
    "Narayani": single("Devghat", 27.71, 84.43, 265),
    "Bagmati": single("Khokana", 27.632222, 85.293333, 50),
    "West Rapti": single("Kusum", 28.0075, 82.093889, 960),
}


def site_index():
    return {site: river for river, config in RIVERS.items() for site in config.sites}
