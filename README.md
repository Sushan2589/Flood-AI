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

Initial repository setup for ForgeHacks December 2026. The reserved directories are `pages/` for Streamlit views and `services/` for data access, forecasting and notifications.

There is no runnable application, trained model or active warning service in this repository. Forecasts and warning thresholds will require local validation before operational use.
