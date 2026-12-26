# Connected data and training plan

## Connected mode

`services/telemetry.py` requests [Open-Meteo Flood](https://open-meteo.com/en/docs/flood-api) discharge and [weather](https://open-meteo.com/en/docs) for the locations in `demo.SITES`. The dashboard uses Gongar, Singati and Busti rather than the reference model’s four input locations. Do not feed this snapshot directly into that model.

Daily dates use UTC across both requests. The last seven completed days supply history. Today and tomorrow supply the discharge outlook. Singati weather includes precipitation, temperature extremes and optional soil moisture at 23:00 UTC on the last completed day. Model output is distinct from DHM station observations.

`live.source()` keeps a complete result per session. On the next Streamlit rerun it retries after 30 minutes on success or one minute on failure. A new UTC day invalidates the cache. An idle browser does not poll. The sidebar refresh bypasses either timeout.

A missing required date, null flow, negative precipitation, unexpected unit or failed request triggers whole-page demo fallback. Zero values remain valid. Missing optional moisture displays as unavailable. Dashboard dates indicate the period represented, not ensemble initialization time.

## Model preparation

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

## National network

The national view requests daily discharge separately from Tamakoshi weather. Locations use [DHM station records](https://dhm.gov.np/hydrology/realtime-stream). The eight site markers represent station coordinates. The discharge estimates represent nearby grid cells.

The nearest cells at Chatara, Chisapani, Devghat and Khokana returned much smaller flows than adjacent channels. We inspected a 3×3 neighborhood at 0.05° spacing over eight days in December 2026 and fixed provisional nearby cells in services/national.py for these four locations. Kusum and the three original locations retain direct coordinate queries. Cells never change based on current discharge. Larger flow alone cannot confirm river identity. Verify drainage area and gauge agreement before operational interpretation.

Missing site data stays unavailable. A whole request failure switches the entire national view to labeled fictional values. No new river uses local AI, site warning levels or Singati weather.
