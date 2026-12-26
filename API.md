# Local research API

From the project root, use 64-bit Python 3.13 and a virtual environment. In PowerShell run

```powershell
.\.venv\Scripts\python -m pip install -r requirements-api.txt
npm ci  # Optional for API-only use
$env:FLOODAI_MODEL_DIR = 'D:\alljoblibs'
.\.venv\Scripts\python -m uvicorn api:app --host 127.0.0.1 --port 8914
```

The variable points at the directory containing the four trusted files, for example koshi_bundle.joblib. Default is models/. Restart after changing configuration. See [model guide](MODEL_GUIDE.md) before interpreting a result. Use the CPU wheel of PyTorch on Linux. This is a local run path independent of the older Streamlit container.

[Interactive documentation](http://127.0.0.1:8914/docs) · [OpenAPI](http://127.0.0.1:8914/openapi.json)

All endpoints are read-only GET requests. Use tamakoshi, koshi, karnali or narayani in place of {basin}.

| Route | Content |
|---|---|
| /api/basins | Recognized IDs |
| /api/health | Local file presence and last successful request per basin |
| /api/{basin}/health | Digest, deserialization and feature count check |
| /api/{basin} | Full snapshot including request coordinates and site keys |
| /api/{basin}/observations | Most recent completed UTC day of modeled inputs |
| /api/{basin}/history | 45 days of model data in chronological order |
| /api/{basin}/forecast | Research discharge, six members, Ridge coefficients, persistence and feature summaries |
| /api/{basin}/uncertainty | Experimental padded quantiles and recent replay hits |
| /api/{basin}/risk | Research discharge levels. No probability |
| /api/{basin}/anomalies | Upstream daily difference versus the saved p99 |
| /api/{basin}/warnings | Simulation status. No notification transport |

A cold request reads private artifacts and contacts Open-Meteo. Successful snapshots expire after 30 minutes or UTC midnight. The response includes retrieval time, forecast date and source. Data can be revised. Discharge is in m³/s, rain in mm, snow in cm, soil water in m³/m³, temperature in °C and radiation in MJ/m². An unavailable forecast returns HTTP 502 for missing environmental inputs or 503 for a model error. Unknown basin and section return 404 and 422 respectively. No silent demo fallback.

Run `python -m unittest` in the configured environment to exercise the private checks. Without the variable, private tests skip. Never expose developer logs or private artifacts over HTTP.
