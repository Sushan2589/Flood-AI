# Running Flood AI on a private host

A public checkout supports the dashboard, demo fallback and summary scores. The full inference release needs trusted files supplied separately. Confirm redistribution rights before exposing the model service to others.

## Prepare the release

Use Python 3.13 and install requirements.txt on the trusted training machine. Run `python prepare_release.py`. It loads both model bundles, exercises inference and verifies the historical test file before writing `artifacts/flood-ai-private.zip`. Keep the archive private. Extract into an empty directory on a trusted Linux x86-64 host.

## Start with Docker Compose

From the extracted directory run

```sh
docker compose up --build -d
docker compose logs flood
curl -fsS http://127.0.0.1:8501/_stcore/health
```

The image installs libgomp1 and runs as UID 10001. Allow that user read access to the mounted files. Compose mounts the following files read-only outside the image.

- models/tamakoshi_ultimate_model.joblib
- models/phase11b/candidates.joblib
- models/phase11b/holdout.csv

Startup runs `python release_check.py` before serving traffic. Missing or mismatched release files must be investigated. Never override a digest to accept an unknown joblib file. The original XGBoost serialization emits a compatibility warning. Recheck inference on every runtime upgrade.

Compose binds to loopback. For remote access configure a TLS reverse proxy with WebSocket support and access controls. Allow outbound HTTPS to Open-Meteo. Keep the previous private release until verification succeeds.

## Verify after startup

1. Confirm health returns ok. Open the dashboard in a browser and check the source badge and request time.
2. In Model Intelligence, verify 1,096 dates and 28 high-flow days across all years. Open Feature importance.
3. With demo mode off and the source available, run Current estimates. Confirm both outputs use the same window.
4. Turn on demo mode and check that scenario changes affect only simulations. No notification is sent.
5. If checks fail, run `docker compose down` and restart the last verified release from its own directory.

For a Python-only host, install libgomp1 and the pinned requirements, then run `python release_check.py` followed by `python -m streamlit run app.py`. Streamlit Community Cloud from the public repository alone runs without the private bundles.
