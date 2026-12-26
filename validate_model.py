"""Reproduce a retrospective consistency check against modeled discharge."""
from datetime import date, datetime, timedelta, timezone
from statistics import mean

from services.ensemble import load, predict
from services.model_inputs import history
from services.telemetry import request, WEATHER


def archive(end):
    """92 days through end, using archived weather outside the live window."""
    def dated(url, params):
        params = dict(params)
        del params["past_days"], params["forecast_days"]
        if url == WEATHER:
            url = "https://historical-forecast-api.open-meteo.com/v1/forecast"
        return request(url, dict(params, start_date=str(end-timedelta(days=91)), end_date=str(end)))

    return history(end+timedelta(days=1), 92, dated)



def evaluate(rows, bundle):
    if len(rows) < 8:
        raise ValueError("Need at least seven inputs and a next-day target")
    targets = rows[7:]
    windows = [rows[i-7:i] for i in range(7, len(rows))]
    predictions = predict(bundle, windows)
    errors, persistence, intervals, crossings, positives = [], [], [], [], []
    flagged = []
    for window, result, target in zip(windows, predictions, targets, strict=True):
        if (target.day-window[-1].day).days != 1:
            raise ValueError("Nonconsecutive target")
        errors.append(abs(target.main-result.flow))
        persistence.append(abs(target.main-window[-1].main))
        intervals.append(result.lower <= target.main <= result.upper)
        crossings.append(result.lower > result.flow)
        flagged.append(result.flow >= result.threshold or result.score >= .60)
        positives.append(target.main >= result.threshold)
    return {
        "first_target": str(targets[0].day),
        "last_target": str(targets[-1].day),
        "n": len(targets),
        "model_mae_m3s": mean(errors),
        "persistence_mae_m3s": mean(persistence),
        "range_hit_fraction": mean(intervals),
        "lower_above_point": sum(crossings),
        "targets_at_or_above_threshold": sum(positives),
        "reference_red_flags": sum(flagged),
        "missed_exceedances": sum(a and not b for a, b in zip(positives, flagged)),
        "false_flags": sum(b and not a for a, b in zip(positives, flagged)),
    }


if __name__ == "__main__":
    print("Retrospective Open-Meteo comparison only. No independent gauge labels.")
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--end", type=date.fromisoformat, help="Last archived UTC date YYYY-MM-DD")
    end = parser.parse_args().end
    today = datetime.now(timezone.utc).date()
    if end and end >= today:
        parser.error("Choose a completed UTC day")
    result = evaluate(archive(end) if end else history(today, 92), load())
    for key, value in result.items():
        print(key, value)
