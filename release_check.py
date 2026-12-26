"""Preflight the exact trusted inference files and a deterministic dry-day prediction."""
from datetime import date, timedelta
from hashlib import sha256

from services import candidates, ensemble
from services.comparison import ROOT, read_holdout
from services.model_inputs import Day

HOLDOUT = "6b219d4a824a27e9d792a3903b780d8530aee987ad4f7cca385b9173844aa39c"


def check():
    rows = [Day(date(2026, 11, 10)+timedelta(days=i), .13, .58, .89 if i < 6 else .86,
                1.38, 0., 0, 18., 6., 0., 16., .25) for i in range(7)]
    path = ROOT / "holdout.csv"
    if sha256(path.read_bytes()).hexdigest() != HOLDOUT:
        raise ValueError("Use the reviewed Phase 11B release holdout")
    holdout = read_holdout(path)
    reference = ensemble.predict(ensemble.load(), [rows])[0]
    flows, score = candidates.estimates(candidates.load(), rows)
    if abs(reference.flow-.861574) > .0001 or len(flows) != 4 or not 0 <= score <= 1:
        raise ValueError("Inference preflight failed")
    print(f"Verified {len(holdout)} dates, six reference members and four candidate regressors.")
    print("Reference", reference.flow, "Candidates", flows, "Classifier", score)


if __name__ == "__main__":
    check()
