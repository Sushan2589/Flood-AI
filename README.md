# Flood AI

Explore daily river flow across Nepal, from snow and rain to a six-model research forecast. **This project does not issue emergency alerts.** Use [Nepal DHM](https://www.dhm.gov.np/) for official guidance.

![Illustrated Himalayan opening of the Flood AI river journal](docs/journal.jpg)

## Public demo

[Explore Flood AI](https://flood-ai-nepal.streamlit.app/) · [Saved demo](https://sushan2589.github.io/Flood-AI/) · [Watch the one-minute tour](https://sushan2589.github.io/Flood-AI/demo.html) · [Download the video](https://sushan2589.github.io/Flood-AI/media/devpost.mp4)

Streamlit serves the interactive journal and runs the Python forecasting API on demand. Choose a river on Forecast to request an estimate. The first request after a restart may take a few minutes. Check the retrieval time and input dates before interpreting a result.

GitHub Pages displays four precomputed research forecasts for **December 27, 2026 UTC**. The public browser does not run the private models. On Monitoring, **Check latest modeled flow** separately requests today's selected grid estimate from Open-Meteo. If the request fails, the saved values remain labeled. The warnings view is a simulation.

## Streamlit Community Cloud

Deploy `Sushan2589/Flood-AI` from `main` with entry point `cloud/streamlit_app.py` and **Python 3.13**. The adjacent requirements pin a Linux x86-64 CPU wheel. In Advanced settings, set this top-level secret using a fine-grained token restricted to **Contents read-only** on the private Flood-AI-models repository.

```toml
FLOODAI_MODEL_TOKEN = "<private read-only token>"
```

Keep the value out of Git. Rotate it in Streamlit before expiry. On first use the server downloads the selected bundle from the private research-v1 release, verifies its pinned SHA-256 digest and caches it outside the web root. A restart may require new downloads. Only one basin model stays cached in memory. Successful forecasts are reused for up to 30 minutes within the same UTC day. Missing credentials, download failures and upstream outages can prevent new forecasts. The separate Pages demo remains available.

For local use with the API dependencies and original bundles configured below, run `python -m streamlit run cloud/streamlit_app.py`. Open `/journal/` for the site, `/docs` for the API, and `/api/health` for server status. Verify inference via `/api/tamakoshi`, `/api/koshi`, `/api/karnali` and `/api/narayani`. The journal uses the public Pages fonts and Three.js assets. No alert delivery is enabled.

## Refresh and verify GitHub Pages

Start the private service below. Run `python checks/export_pages.py` from the project root to validate all four forecasts and export display fields only. Inspect the changes under `site/snapshots/`, update the date and coverage notes here and in DEVPOST.md, then commit the reviewed files. Snapshots do not refresh automatically. Never put Joblibs, API keys or raw training data in site/.

The [Pages workflow](.github/workflows/pages.yml) builds a static artifact on a standard GitHub-hosted Linux runner when main receives site or build changes. No private runtime or model credentials are needed. To preview after npm ci, run `node build-pages.js` from a clean checkout and `python -m http.server 8920 --bind 127.0.0.1 --directory artifacts/pages`, then visit [the local Pages preview](http://127.0.0.1:8920/Flood-AI/). Use an empty output path as the script argument for a repeat build.

With Playwright installed, verify a Pages deployment using

```powershell
python checks/pages.py
python checks/browser.py https://sushan2589.github.io/Flood-AI
python checks/video.py
```

## Start the local website

Use Python 3.13, Node.js with npm and PowerShell from this directory. If you already have the configured environment, skip the first three lines.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-api.txt
npm ci
$env:FLOODAI_MODEL_DIR = 'D:\alljoblibs'
.\.venv\Scripts\python -m uvicorn api:app --host 127.0.0.1 --port 8914
```

Open [Flood AI](http://127.0.0.1:8914) or [interactive API docs](http://127.0.0.1:8914/docs). Stop with Ctrl+C. The frontend uses native JavaScript modules. npm installs local fonts and the optional Three.js renderer. No separate frontend server is needed.

- Explore the illustrated home story, basin monitoring, forecast, AI Intelligence, warnings and mission pages.
- Monitoring opens in 2D. Select **3D terrain** to rotate the relief, then zoom to a point. Elevation is exaggerated and the river lines are generalized.
- Forecast compares the next modeled day with persistence. Only completed UTC days feed the stack. No fake live fallback is used.
- Tamakoshi, Koshi, Karnali and Narayani each require their original private file named `<basin>_bundle.joblib`. The first request can take time to load a model and retrieve Open-Meteo data. A public clone alone has the story, safety guidance and source information, with explicit errors on unavailable estimates.
- The forward method and several input formulas were reconstructed from metadata. The diagnostic replay found poor interval coverage for some basins. These estimates are experimental and must not drive warnings.

[API guide](API.md) · [Model inventory and replay](MODEL_GUIDE.md) · [Design research](DESIGN.md) · [Older Streamlit benchmark](BENCHMARK.md)

## Checks

Run `.\.venv\Scripts\python -m unittest -q` with the model directory configured. For browser testing, install Playwright in a development environment with `python -m pip install playwright`, then `python -m playwright install chromium`. With the site running, use `python checks/live.py` for real data checks and `python checks/browser.py` for UI checks. The checks exercise both desktop and phone widths, a simulated unavailable provider and keyboard controls. They send no alerts.

## Original Streamlit workspace

The previous Streamlit dashboard, experimental Singati models and six-river national view are still available. The [ForgeHacks walkthrough](DEVPOST.md) and [private deployment guide](DEPLOYMENT.md) describe that earlier application only. They do not package the new site.

![Overview showing modeled discharge and the three basin sites](docs/overview.png)

## National overview

Open **National overview** in the sidebar or visit `/national`. Select a river marker or use the dropdown to explore Tamakoshi, Saptakoshi, Karnali, Narayani, Bagmati and West Rapti. Tamakoshi has three sites. Each additional river has one.

Compare daily modeled discharge or percentage change from the first day. Export selected series in m³/s. The map uses a bundled [Natural Earth](https://www.naturalearthdata.com/) outline and DHM site coordinates. Grid alignment is provisional. See [data notes](DATA.md). Within Streamlit, local model inference remains specific to Singati.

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
