# Flood AI

Flood AI is a proposed flood forecasting and early warning tool for communities and municipal teams in Nepal. The initial focus is the Tamakoshi basin, with Koshi and Karnali as potential future coverage areas.

## The problem

A river gauge shows current conditions. People downstream also need to know how quickly the river is rising, whether it could cross a danger threshold, and how recent the observations are. Scattered readings and late warnings leave less time to prepare.

## Proposed solution

Combine river discharge and weather observations to estimate flow 24 hours ahead. A stacked ensemble would use recent changes in flow, upstream travel times and basin conditions to forecast discharge. The dashboard would show the estimate alongside an uncertainty range, flood probability and local warning thresholds.

## Planned features

- **Basin overview** with a map, current risk level, observation time and clear labels for live, stale or fallback data.
- **Forecast and history** with observed and predicted flow on the same chart, including uncertainty bounds and threshold crossings.
- **Early warnings** with text and color for Normal, Watch and Alert levels, plus duplicate suppression for municipal email notifications.
- **Surge investigation** to assess whether sudden upstream changes can signal hazards even when local rainfall is low.

## Intended technology stack

| Area | Tools and approach |
| --- | --- |
| Interface | Python, Streamlit, Plotly charts and PyDeck maps |
| Data | Open-Meteo Flood and Weather APIs, pandas and NumPy |
| Forecasting | scikit-learn, XGBoost, LightGBM and CatBoost, with joblib for model storage |
| Notifications | Python SMTP email with credentials supplied at runtime |

Nepal's Department of Hydrology and Meteorology and the Copernicus Climate Data Store are additional data sources to evaluate.

## Development status

The Streamlit Overview runs on a fixed fictional snapshot for Singati. Explore the discharge chart, pan or zoom the illustrated basin, and select **View forecast** for the sample range. Refresh reloads the same data. The generated terrain is illustrative. The River map page also provides an offline coordinate plot with selectable markers, pan, zoom and a station list. Coordinates come from Nepal DHM site records for [Gongar/Jagat](https://www.dhm.gov.np/hydrology/hms-Single/120), [Singati](https://www.dhm.gov.np/hydrology/rainfallSingle/114) and [Busti](https://www.dhm.gov.np/hydrology/hms-Single/106). Singati is a rainfall site. All flows and risk labels are fictional.

Use the sidebar for Overview, River map, Forecast, History, Simulator and Alerts. Forecast compares the 24-hour sample with thresholds. History filters six-hour samples and exports CSV. Simulator compares hypothetical discharge and probability values without running a model. Alerts supports session-only review and email or SMS previews without delivery.

See [Data and training notes](DATA.md) for the reference workflow and replacement plan. Switch themes from Settings.

No live APIs, model inference or notifications are connected. Do not use this demo for flood decisions.

## Run locally

From the repository root with Python 3.13 on Windows PowerShell, run

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run app.py
```
