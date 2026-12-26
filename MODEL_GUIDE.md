# Multi-basin research models

The four owner-supplied LZMA Joblibs are separate from the original 58-column Singati model and the locally retrained candidates. No weights were retrained. The supplied directory contains no training notebook or model class definition. Code rejects any file outside the four pinned digests before deserialization. Hashes identify the owner's copies, they cannot prove an unknown pickle is safe. Never accept uploads.

| Bundle | Target | Tributaries | Columns |
| --- | --- | ---: | ---: |
| Tamakoshi | Busti | 2 | 85 |
| Koshi | Saptakoshi | 3 | 92 |
| Karnali | Chisapani | 3 | 92 |
| Narayani | Devghat | 3 | 92 |

The files contain scikit-learn 1.6.1 metadata, five tree regressors, PyTorch tensors and a StandardScaler, a positive Ridge regressor, two quantile regressors, thresholds and saved scores. See requirements-api.txt for the tested runtime. Exact original training versions are unknown. XGBoost reports an older serialization.

## Verified and reconstructed steps

The saved snapped points determine discharge queries. The target and glacier coordinates determine weather queries. Use 45 complete UTC days before the forecast date. Reject gaps, wrong units, invalid coordinates and missing values. The station names describe model locations, not gauges. Data can be revised. A next-day estimate based on yesterday is for today UTC. It cannot establish 24 hours of warning.

The adapter orders columns by feature_cols. It computes backward daily discharge changes (not physical water speed), second differences, daily fractions and one to seven day lags, upstream shares, rolling sample statistics, rainfall and snow totals, seasonality and a melt proxy. The 30-day window includes the input day. No centered windows. Temperature is °C, rain mm, snow cm, radiation MJ/m², flow m³/s.

The following are research assumptions inferred from names, saved training statistics and output scales. They require the training notebook for verification.

- Daily mean near-surface soil moisture scaled to the saved training extrema, 60/40 valley/glacier rain, exponentially weighted precipitation with alpha 0.2 and runoff weighted by saturation.
- Positive glacier maximum temperature times solar radiation, trailing melt means, rain times positive temperature. Melt is an index, never measured meltwater.
- Linear projections, layer normalization, SiLU, three residual additions and expm1 on the neural head. State shapes and scaler are supplied. Activations and the inverse transform are inferred. Tree outputs and the Ridge combination are in discharge scale. Use model_order, never alphabetical order.
- Quantiles 0.10 and 0.90 are confirmed. Subtract and add the saved conformal pad, clip negative lower bounds and suppress crossed bands. Calibration data and the original application of padding are unavailable. No classifier in these four bundles. Research levels use only the saved discharge cutoffs. Upstream change above its saved p99 is a statistical flag only.

## Diagnostic replay

Fifteen target dates from 11–25 December 2026, using the preceding rows of a single Open-Meteo download. Results are sensitive to data revisions. This short scale check helped assess the reconstruction and is not independent validation.

| Basin | Stack MAE m³/s | Persistence MAE m³/s | Padded hits / 15 |
| --- | ---: | ---: | ---: |
| Karnali | 11.55 | 19.58 | 11 |
| Koshi | 16.80 | 6.58 | 2 |
| Narayani | 7.82 | 12.48 | 12 |
| Tamakoshi | 9.61 | 0.88 | 3 |

Never describe the interval as calibrated 80% coverage. Do not use these results to issue alerts, infer inundation or identify a glacial lake outburst. Obtain the original training code, compare feature vectors and network outputs, evaluate independent flood seasons and validate against DHM gauges first.

The old reference app remains separate. Its dry regression window matched the original rounded Singati estimate of 0.862 m³/s and range 0.795–0.865. Those outputs should never be substituted for Busti.
