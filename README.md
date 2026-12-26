# Flood AI

A Streamlit dashboard for exploring daily river discharge across six rivers in Nepal. Built for ForgeHacks December 2026. **Research prototype only. Never use it to issue warnings.**

[Hackathon walkthrough](DEVPOST.md) · [Deployment](DEPLOYMENT.md) · [Model comparison](BENCHMARK.md)

![Overview showing modeled discharge and the three basin sites](docs/overview.png)

## National overview

Open **National overview** in the sidebar or visit `/national`. Select a river marker or use the dropdown to explore Tamakoshi, Saptakoshi, Karnali, Narayani, Bagmati and West Rapti. Tamakoshi has three sites. Each additional river has one.

Compare daily modeled discharge or percentage change from the first day. Export selected series in m³/s. The map uses a bundled [Natural Earth](https://www.naturalearthdata.com/) outline and DHM site coordinates. Grid alignment is provisional. See [data notes](DATA.md). Local model inference remains specific to Singati.

## Why compare forecasts?

A lower average error can hide missed high-flow days. Flood AI lets municipal teams explore conditions at Gongar, Singati and Busti, compare models with yesterday’s flow, and rehearse a hypothetical alert without sending it.

## Architecture

```mermaid
flowchart LR
    A[Open-Meteo Flood and Weather] --> B[Source validation and cache]
    C[Fictional fallback] --> D[Streamlit and Plotly]
    B --> D
    E[Seven completed UTC days] --> F[Singati feature adapters]
    F --> G[Private reference and candidate models]
    G --> H[Model Intelligence]
    I[Historical holdout] --> H
    H --> D
    J[Scenario inputs] --> K[Simulator and alert preview]
```

Python, NumPy and pandas handle the data. The model runtime uses scikit-learn, LightGBM, CatBoost, XGBoost and joblib.

## Development status

Overview, Forecast, River map and History request [Open-Meteo](https://open-meteo.com/) data by default. The dashboard shows modeled daily discharge for three locations, with weather for Singati. Tomorrow is the next UTC calendar day. The optional local ensemble runs separately from this feed. Neither view provides operational warnings.

- **Refresh source** requests both feeds again. The timestamp shows when the request started in Nepal time. It does not identify the model run.
- **Use demo data** switches to a fixed fictional snapshot. If either required feed fails, the dashboard labels the fallback and uses the demo throughout the page. Use **Refresh source** to retry.
- **History** exports three or seven completed UTC days in connected mode. Demo history uses six-hour intervals.
- **Simulator and Alerts** always use fictional inputs. They never send notifications or evaluate the connected data.

Coordinates come from Nepal DHM site records for [Gongar/Jagat](https://www.dhm.gov.np/hydrology/hms-Single/120), [Singati](https://www.dhm.gov.np/hydrology/rainfallSingle/114) and [Busti](https://www.dhm.gov.np/hydrology/hms-Single/106). Singati is a rainfall site. River grid cells can represent different streams from those intended. The terrain illustration is decorative.

This prototype is unsuitable for emergency decisions. See [Data and training notes](DATA.md) for the source contract and validation plan.

## Run locally

From the repository root with Python 3.13 on Windows PowerShell, run

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run app.py
```


No API keys are required. Run the offline checks with `.\.venv\Scripts\python -m unittest` from the project root.


## Optional local ensemble

Open **Forecast**, select **Singati** with demo mode off, and choose **Run experimental model**. The app reads the original local bundle from `Reference Project/tamakoshi_ultimate_model.joblib` or the same trusted file under `models/`. The bundle is excluded from Git. A clean checkout without it can still run the standard dashboard. Never load untrusted joblib files.

The model estimates today's UTC daily flow from yesterday's completed inputs. It uses a different Singati river cell from the main chart. Two retrospective comparisons favored persistence over this model. See [model validation](VALIDATION.md) for the results and limitations.


## Retraining and benchmark

See [the 1997–2025 benchmark](BENCHMARK.md) for download, training and evaluation commands. The selected ExtraTrees candidate improved average test error but missed more high-flow days than the reference. The experimental dashboard continues to use the original local model.


## Model Intelligence

Open **Model Intelligence** in the sidebar, or visit `/intelligence`.

- **Benchmark** compares the local holdout by year and model. Drag the timeline handles to inspect a period. The year selector controls metrics. Choose **High-flow detection** to inspect missed days and false flags.
- **Feature importance** ranks the fitted ExtraTrees and LightGBM predictors. The charts summarize training importance, not the cause of a particular prediction.
- **Current estimates** runs the local models on one shared seven-day reference window when requested. Switch off demo mode first. The result estimates today's UTC flow and cannot trigger an alert.

A checkout without local artifacts shows published summary metrics. To enable all views, follow [the benchmark instructions](BENCHMARK.md), including the original trusted reference model. The candidate loader checks the SHA-256 of the original training run before opening the joblib file. If you retrain locally, only after verifying that you generated the file yourself, set the following in the same PowerShell session before starting Streamlit.

```powershell
$env:FLOODAI_CANDIDATE_SHA256 = (Get-FileHash .\models\phase11b\candidates.joblib -Algorithm SHA256).Hash
```

Never trust a digest computed from an unknown download. A new training run with different winning estimators requires updating the comparison labels and rules.
