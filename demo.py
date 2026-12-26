"""Fixed fictional snapshot shared by all demo views."""
from datetime import datetime, timedelta

NOW = datetime(2026, 7, 18, 8)
TOMORROW = NOW + timedelta(days=1)
LOW, FORECAST, HIGH = 440, 475, 520
WATCH, DANGER = 450, 500
PROBABILITY, RAIN = 42, 36
EVENTS = [("07:45", "⚠", "Watch issued at Singati"), ("06:30", "☂", "Rainfall increased")]
FLOWS = [238, 245, 241, 249, 258, 262, 271, 269, 282, 290, 296, 311,
              304, 320, 333, 329, 351, 360, 369, 366, 375, 395, 402, 413, 420]
DATES = [NOW - timedelta(hours=6*i) for i in reversed(range(len(FLOWS)))]
STATIONS = [
    ("Gongar", 280, "Rising", "Normal", 595, 182),
    ("Singati", FLOWS[-1], "Rising", "Watch", 643, 519),
    ("Busti", 465, "Steady", "Normal", 783, 828),
]


# DHM site coordinates only. All measurements in STATIONS are fictional.
SITES = {
    "Gongar": (27.820186, 86.226, "Gongar/Jagat · River station", "hms-Single/120"),
    "Singati": (27.756831, 86.193569, "Singati · Rainfall station", "rainfallSingle/114"),
    "Busti": (27.6361, 86.0846, "Busti · River station", "hms-Single/106"),
}


SOIL = 32  # Fictional soil moisture (%)
WATCH_PROB, ALERT_PROB = 35, 60


def level(flow, probability=0):
    if flow >= DANGER or probability >= ALERT_PROB:
        return "Alert"
    if flow >= WATCH or probability >= WATCH_PROB:
        return "Watch"
    return "Normal"


# Six-hour totals ending at the corresponding timestamp.
RAIN_SERIES = [0, 0, 1, 3, 2, 1, 0, 2, 4, 6, 2, 3, 5, 1, 4, 4, 7, 5, 3, 6, 4, 6, 9, 13, 8]
HISTORY = {
    "Singati": FLOWS,
    "Gongar": [round(flow * 2 / 3) for flow in FLOWS],
    "Busti": [flow + 45 for flow in FLOWS[:-2]] + [465, 465],
}


def history(site, hours):
    start = NOW - timedelta(hours=hours)
    return [(stamp, flow, rain) for stamp, flow, rain in
            zip(DATES, HISTORY[site], RAIN_SERIES, strict=True) if start < stamp <= NOW]


# Explicit hypothetical inputs, not learned relationships.
SCENARIOS = {
    "Baseline": (FORECAST, PROBABILITY),
    "Below watch": (390, 18),
    "Upstream surge": (545, 72),
    "High probability": (430, 65),
    "Custom": (FORECAST, PROBABILITY),
}
