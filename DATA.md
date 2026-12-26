# Replacing the demo snapshot

The local reference contains inference code, a serialized model and fallback examples.
It provides no reproducible training script or labeled training set. The fallback
has a different discharge scale from this UI. Keep those values separate.

Use `demo.py` as the adapter boundary. Supply a consistent snapshot before
rendering any page. Times are Nepal local time, flows are m³/s, rain is mm and
probabilities are percentages. Replace the sample thresholds with independently
validated station-specific rules. Never use the Singati rainfall site as a measured
discharge gauge.

## Training plan

- The reference requests daily Open-Meteo discharge and weather, plus hourly
  soil moisture. Retain source, timestamp, units and missingness. Distinguish
  modeled discharge from observed gauge records. Align by timestamp before joining.
- Obtain quality-controlled historical discharge from a verified gauge for labels.
  Predict flow 24 hours after issue time. Use only inputs available at issue time,
  including previous discharge, upstream lags, trailing 3/7-day rain, soil moisture
  and temperature. Avoid filling missing values with zero or future data.
- Split chronologically with a forecast-horizon gap. Hold out entire flood events
  and a final season. Compare persistence with tree models before stacking.
  Train a stacker only on out-of-fold predictions from earlier training windows.
- Measure discharge MAE, interval coverage and width, probability calibration,
  missed events, false alarms and warning lead time by station and season.
  Document the model version, feature order and validation period before integration.

## Demo fixtures

Change values in `demo.py`. The 25 synthetic samples are six hours apart.
History uses intervals ending inside the selected window. Its rainfall values are
basin totals per interval. Gongar and Busti series are illustrative transformations
of Singati. Replace these with independently sourced station series. Resample
the UI for daily inputs rather than treating daily data as six-hour measurements.
Keep station metadata, event times, thresholds, scenarios and the snapshot aligned.
Run `python -m unittest` inside the virtual environment after updating fixtures.
