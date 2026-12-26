# Flood AI | What does a lower error hide?

**Track** · AI for Social Good

**Pitch** · Explore Nepal’s Tamakoshi river forecasts, compare models on high-flow days and rehearse alerts before trusting a prediction.

## Inspiration

Imagine reviewing two models for a municipal planning team. One has lower average error. The other catches more days when discharge crosses a threshold. Which would you want to see before a storm? We built Flood AI to put both results in front of the people asking that question.

## What it does

Explore modeled daily discharge at three locations, inspect recent history and compare today’s experimental estimates at Singati. Model Intelligence shows where the predictions diverge, which features the models relied on and how often they missed high flow. A separate simulator lets teams rehearse an upstream surge and preview an alert without sending it.

## How we built it

We started with a pre-existing Tamakoshi forecasting project and its trained ensemble. The original model predates this entry. For ForgeHacks we rebuilt the Streamlit interface, added source validation and labeled fallback data, aligned the original model’s river cells and units, and built a historical comparison pipeline. We used Python, pandas, NumPy and Plotly with scikit-learn and gradient boosting libraries. We used AI assistance for development, the illustrative terrain and demo narration.

We assembled 10,592 daily records from Open-Meteo covering 1997–2025. We trained four discharge regressors and two classifiers. We chose ExtraTrees on validation data and held out 2023–2025 for testing the new candidates.

## What surprised us

On 1,096 test days, ExtraTrees reduced mean absolute error from 0.1584 to 0.1441 m³/s compared with carrying yesterday’s flow forward. But it missed 11 of 28 high-flow days. The original ensemble missed nine. We kept the candidate experimental. The original training dates are unknown.

## Limits and next steps

These are modeled river cells. The 6.69 m³/s research threshold has no established relationship to local danger levels. Before any operational use, we need gauge observations, real-time evaluation and local review of thresholds. No warnings are sent.

## Judge walkthrough

| Video time | Action |
| --- | --- |
| 0:00 | Check the source label and switch from Singati to Gongar on River map. |
| 0:30 | Inspect History, then Model Intelligence and the held-out errors. |
| 0:51 | Compare missed days, feature importance and current estimates. |
| 1:20 | Select the upstream surge scenario and preview a notification. |

[Public repository](https://github.com/Sushan2589/Flood-AI) · [Benchmark](BENCHMARK.md) · [Deployment](DEPLOYMENT.md)

The public checkout includes summary scores. The video shows the private release with trusted model files.

## Organizer checklist for the team

- Confirm team names, prior work attribution and permission to use the original ensemble.
- Upload the narrated video to a public video host and check the link while signed out.
- Include the public repository, screenshots, description and track. Add a hosted app link only after testing it.
- Review the [submission requirements](https://forgehacks-december-2026.devpost.com/) and [rules](https://forgehacks-december-2026.devpost.com/rules) before submitting.
