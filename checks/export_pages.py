"""Export only the display fields for the public, dated research demo."""
import json
from pathlib import Path
from live import check, read

DEST = Path(__file__).resolve().parents[1] / "site" / "snapshots"


def project(d):
    result = {k: d[k] for k in ("basin", "retrieved", "source", "target", "units", "experimental")}
    assert result["experimental"] and result["source"] == "Open-Meteo / GloFAS"
    result["sites"] = [{k: s[k] for k in ("name", "lat", "lon", "field")} for s in d["sites"]]
    result["history"] = [{k: row[k] for k in ("date", "q_target")} for row in d["history"]]
    fields = {
        "observations": ["date", "valley_rain_sum", "glacier_snowfall_sum", "soil",
                         *(s["field"] for s in d["sites"])],
        "forecast": ["discharge", "persistence", "members", "weights", "intercept",
                     "feature_count", "melt_index", "saturation", "change", "acceleration", "basin_rain"],
        "risk": ["level", "watch", "danger"],
        "anomalies": ["upstream_change", "cutoff", "surge"],
        "uncertainty": ["lower", "upper", "recent_hits", "days", "calibrated"],
    }
    for section, names in fields.items():
        result[section] = {k: d[section][k] for k in names}
    return result


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without Python optimization so checks are enabled")
    keys = ("tamakoshi", "koshi", "karnali", "narayani")
    assert set(read("basins")) == set(keys)
    batch = {key: project(check(key)) for key in keys}
    assert len({d["target"] for d in batch.values()}) == 1
    DEST.mkdir(exist_ok=True)
    for key, data in batch.items():
        assert data["basin"] == key
        (DEST / (key+".json")).write_text(json.dumps(data, indent=2, allow_nan=False)+"\n", encoding="utf8")
