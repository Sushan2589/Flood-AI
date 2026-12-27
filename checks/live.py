"""Verify a running local service against its current Open-Meteo windows."""
from datetime import date, timedelta
from json import load
from math import isclose
from urllib.request import urlopen


def read(path):
    with urlopen("http://127.0.0.1:8914/api/" + path, timeout=150) as response:
        return load(response)


def check(key):
    snapshot = read(key)
    history = snapshot["history"]
    target = date.fromisoformat(snapshot["target"])
    assert len(history) == 45
    for i, row in enumerate(history):
        assert date.fromisoformat(row["date"]) == target - timedelta(days=45-i)
    assert history[-1] == snapshot["observations"]
    forecast = snapshot["forecast"]
    assert forecast["persistence"] == history[-1]["q_target"]
    assert not snapshot["warnings"]["delivery"] and not snapshot["warnings"]["official"]
    assert snapshot["risk"]["probability"] is None
    assert not snapshot["uncertainty"]["calibrated"]
    assert len(forecast["members"]) == 6
    weighted = sum(value * forecast["weights"][name] for name, value in forecast["members"].items())
    assert isclose(forecast["intercept"] + weighted, forecast["discharge"], abs_tol=.001)
    print(key, target, round(forecast["discharge"], 3), "m3/s", flush=True)
    return snapshot


if __name__ == "__main__":
    assert not read("health")["delivery"]
    for basin in read("basins"):
        check(basin)
