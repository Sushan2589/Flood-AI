"""Seven completed UTC days in, next-day reference-cell discharge out."""
from datetime import date, timedelta
from math import cos, sin, tau

import numpy as np
import pandas as pd

THRESHOLD = 6.69
VALIDATION = date(2020, 1, 1)
TEST = date(2023, 1, 1)


def predictors(window):
    if len(window) != 7 or any(b.day-a.day != timedelta(days=1)
                                for a, b in zip(window, window[1:])):
        raise ValueError("Expected seven consecutive dates")
    last = window[-1]
    angle = tau*last.day.timetuple().tm_yday/365.25
    out = dict(sin=sin(angle), cos=cos(angle), high=last.high, low=last.low,
               moisture=last.moisture, solar=last.solar, hours=last.hours, snow=last.snow,
               wet_rain=last.moisture*last.rain)
    for key in ("main", "upper", "lower", "glacier", "rain"):
        x = [getattr(d, key) for d in window]
        out[key] = x[-1]
        out[key+"_change"] = x[-1]-x[-2]
        out[key+"_prior_change"] = x[-2]-x[-3]
        out[key+"_mean3"] = sum(x[-3:])/3
        out[key+"_mean7"] = sum(x)/7
        out[key+"_peak7"] = max(x)
    return out


def samples(rows):
    if len(rows) < 8 or any(b.day-a.day != timedelta(days=1) for a, b in zip(rows, rows[1:])):
        raise ValueError("Incomplete training calendar")
    x = pd.DataFrame([predictors(rows[i-7:i]) for i in range(7, len(rows))],
                     index=[r.day for r in rows[7:]])
    y = pd.Series([r.main for r in rows[7:]], index=x.index)
    if not np.isfinite(x.values).all() or not np.isfinite(y.values).all():
        raise ValueError("Nonfinite input")
    return x, y


def masks(index):
    # Leave one target day between each fit and its evaluation.
    train = index < VALIDATION-timedelta(days=1)
    validation = (index >= VALIDATION) & (index < TEST-timedelta(days=1))
    return train, validation, index >= TEST


def discharge(model, x):
    return np.maximum(0, x.main.to_numpy()+model.predict(x))
