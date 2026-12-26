# Singati retraining benchmark

**Decision:** Keep the candidates experimental. ExtraTrees improved average discharge error in each test year, but the reference ensemble had lower error on high-flow days and detected more threshold exceedances. No alert rules or dashboard defaults were changed.

## Historical data

[Open-Meteo Flood](https://open-meteo.com/en/docs/flood-api) and [Historical Weather](https://open-meteo.com/en/docs/historical-weather-api) supplied 10,592 complete UTC days from 1997 through 2025. Requests used the [four reference coordinates](VALIDATION.md). The 1996 discharge responses were entirely null, so the archive starts in 1997. The target is modeled daily discharge at the Singati reference cell. The data do not establish performance on physical gauges or actual floods.

Each predictor window ends the day before its target. The 39 features include discharge and precipitation changes, trailing means and maxima, weather, soil moisture and seasonality. These candidates estimate a change from the last discharge. Persistence carries the previous estimate forward. The original ensemble uses the same dated inputs through its own 58-feature adapter.

| Stage | Target dates | Days |
| --- | --- | ---: |
| Initial fit | 1997-01-08 to 2019-12-30 | 8,392 |
| Selection | 2020-01-01 to 2022-12-30 | 1,095 |
| Final test | 2023-01-01 to 2025-12-31 | 1,096 |

The first seven days form the initial input window. One target day separates each stage. All candidates were refit through 2022-12-30 before testing. The reference model's original training dates are unknown. Archived weather and discharge may be revised or unavailable at forecast issue time. This retrospective test does not establish real-time lead time.

## Discharge error

All errors are in m³/s. High-flow MAE uses only the 28 days at or above the reference threshold of 6.69 m³/s.

| Model | Validation MAE | Test MAE | Test RMSE | High-flow MAE |
| --- | ---: | ---: | ---: | ---: |
| Persistence | 0.2276 | 0.1584 | 0.4567 | 1.3032 |
| Reference ensemble | — | 0.2784 | 0.4663 | **1.1070** |
| Ridge | 0.2403 | 0.1642 | 0.4166 | 1.2947 |
| ExtraTrees | **0.1893** | 0.1441 | **0.4117** | 1.2679 |
| Histogram gradient boosting | 0.1963 | 0.1365 | 0.4300 | 1.3941 |
| LightGBM | 0.1972 | **0.1364** | 0.4272 | 1.3632 |

ExtraTrees won on validation MAE. LightGBM had the lowest test MAE, but switching after seeing the test results would require a new holdout. ExtraTrees reduced test MAE by 9.1% versus persistence and 48.3% versus the reference. Approximate paired 95% intervals for the MAE difference were −0.0259 to −0.0040 and −0.1598 to −0.1083 respectively, using 3,000 circular 28-day block resamples. These intervals describe this record only.

## Threshold results

LightGBM beat logistic regression on validation Brier score (0.0216 versus 0.0332). Test Brier scores were 0.0152 for the reference, 0.0168 for LightGBM, 0.0205 for logistic regression and 0.0219 for binary persistence. Lower is better.

A flag means predicted discharge ≥ 6.69 m³/s or classifier score ≥ 0.60. Persistence flags yesterday's exceedance. Counts are days, not independent events.

| Rule | Hits | Missed | False flags |
| --- | ---: | ---: | ---: |
| Persistence | 16 | 12 | 12 |
| Reference | 19 | 9 | 16 |
| ExtraTrees + LightGBM | 17 | 11 | 11 |

The candidate reduced false flags but missed 11 of 28 exceedance days. Seek co-located gauge labels, archived issue-time inputs and a new unseen flood season before considering operational use.

## Reproduce locally

Use the project root, Python 3.13 and the trusted local reference file described in the [README](README.md). Training can run without the reference file. Benchmarking requires it. The existing XGBoost compatibility warning is documented in [validation notes](VALIDATION.md).

```powershell
.\.venv\Scripts\python -m pip install -r requirements-model.txt
.\.venv\Scripts\python download_history.py
.\.venv\Scripts\python benchmark.py
.\.venv\Scripts\python -m unittest -v
```

The downloader reuses complete annual files in `data/singati-v1/`. The benchmark retrains all candidates and writes `candidates.joblib`, `holdout.csv` and `metrics.json` under `models/phase11b/`. Run `train.py` alone for training without comparison. The serialized bundle contains each task's winner name, validation scores, fitted estimators, ordered feature columns, threshold and archive digest. Never deserialize untrusted files.

Archive SHA-256 over annual CSV bytes in ascending year order: `ad327ed6cdab0bf759b6755b8c23d8ee695fd3444e5fea4c7b1aa5dc014b5863`. Seed 2026. Source revisions may change results.
