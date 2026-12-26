# Reference ensemble validation

This is a compatibility check and retrospective comparison. It does not establish accuracy against gauges, operational lead time or flood safety. The original training set and split are unknown.

## Inputs and compatibility

The three dashboard locations and four reference requests use different river cells. Both use m³/s. For 25 December 2026 the dashboard Singati request returned 28.17 and the reference request returned 0.49. Scaling one by a constant would conflate different streams. The ensemble requests its own inputs.

| Role | Latitude | Longitude |
| --- | ---: | ---: |
| Tsho Rolpa | 27.8617 | 86.4769 |
| Gongar | 27.8442 | 86.2205 |
| Singati target | 27.7314 | 86.1628 |
| Lower Tamakoshi | 27.5250 | 86.0750 |

Weather comes from the target coordinates. All inputs use completed UTC dates, including the last day's 23:00 soil sample. This differs from the reference app's mixed time zones and last available hourly value. The engine retains the reference approximations for longer windows, glacial weather and depth layers. They are proxies, not measured features.

With identical inputs, 58 feature values matched the reference for windows ending 2 and 14 November and 5 and 25 December 2026. The central estimate, bounds, score and threshold matched the reference's displayed precision. The local artifact digest is pinned in `services/ensemble.py`. XGBoost 3.4.1 rejected the serialized stream on this Windows setup. Version 3.5.0 loaded it with a compatibility warning. Obtain a native model export and the training environment before upgrading. A digest check detects file changes, not model quality.

## Replay results

Each replay uses 92 dates and 85 next-day targets. Each input contains only the preceding seven days. Persistence carries the most recent flow forward. Targets are Open-Meteo modeled discharge at the reference coordinates, not independent observations. Revised data and overlap with training are possible.

| Target dates (2026, UTC) | Ensemble MAE (m³/s) | Persistence MAE (m³/s) | Targets ≥ 6.69 | Missed | False flags |
| --- | ---: | ---: | ---: | ---: | ---: |
| Jul 8 – Sep 30 | 0.5260 | 0.4356 | 7 | 4 | 6 |
| Oct 2 – Dec 25 | 0.1113 | 0.0598 | 0 | 0 | 0 |

The replay flags flow ≥ 6.69 m³/s or classifier score ≥ 0.60 before display rounding. It does not send notifications. The classifier score has no demonstrated probability calibration. Four late-season lower bounds exceeded the point estimate. The UI withholds these ranges. The reference upper bound is floored at the point estimate, so coverage is not independent.

The ensemble did not beat persistence in either window. Keep it experimental. Obtain verified co-located gauge targets, training provenance and archived issue-time predictors before assessing deployment.

## Reproduce

With the trusted bundle and optional dependencies installed, run these commands inside the virtual environment.

```powershell
python -m unittest -v
python validate_model.py --end 2026-09-30
python validate_model.py
```

The last command uses the latest 92 completed days, originally ending 25 December 2026. For a fixed window use `--end 2026-12-25`. Fixed windows request archived forecast weather instead of the rolling weather service and may produce different results. No raw downloads are committed.
