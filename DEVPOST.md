# Flood AI | Follow the river

**Track** · AI for Social Good

**Pitch** · Follow water from the Himalayas to Nepal’s valleys. Compare six AI estimates, inspect their uncertainty and see where a forecast needs more evidence.

[Try Flood AI](https://flood-ai-nepal.streamlit.app/) · [Saved demo](https://sushan2589.github.io/Flood-AI/) · [Watch the walkthrough](https://sushan2589.github.io/Flood-AI/demo.html) · [Source code](https://github.com/Sushan2589/Flood-AI)

## Inspiration

For a family living beside a river, a sudden change upstream can matter long before the water reaches a crossing. People downstream need to understand both how fast conditions are changing and whether a forecast is trustworthy. We built Flood AI for municipal teams, educators and communities exploring those questions in Nepal.

## What it does

Select Tamakoshi, Koshi, Karnali or Narayani. The terrain shows which locations contribute to the forecast. Trace an upstream input, scrub through 45 days of modeled discharge and compare the next-day estimate with persistence, the simple assumption that flow stays the same. Open a model to inspect its contribution to the combined estimate.

The Streamlit app runs the models on demand using the last complete UTC day of modeled inputs. Check the dates on each forecast. If the server is waking up, the GitHub Pages demo shows a saved run for December 27, 2026 UTC. The warning page shows simulated thresholds and points to Nepal’s official flood information service. No alerts are sent.

## How we built it

We started with a pre-existing Tamakoshi prototype. We credit the original trained ensemble and the four supplied bundles as prior model assets. For ForgeHacks we built the monitoring and comparison tools, integrated the bundles, reconstructed their feature pipeline, tested a read-only FastAPI service and designed a new interactive river journey. We used AI assistance for development, the opening illustration and narration.

The Python service on Streamlit Community Cloud combines daily Open-Meteo discharge and weather with lagged flow, rainfall, soil and glacier features. Five tree models and a residual neural network feed a Ridge regression. Separate quantile models estimate a range. The public site uses JavaScript, SVG and Three.js with generalized Natural Earth rivers and elevation derived from Mapzen terrain tiles. Only projected results and site assets go to GitHub Pages.

## What we learned

In our earlier Singati experiment, ExtraTrees improved mean absolute error by 9.1% over persistence but missed 11 of 28 high-flow days. The original ensemble missed nine. That experiment is separate from the four-basin forecast shown here.

For Koshi, the December 27 saved demo’s experimental band covered only one of the last 15 modeled days. A range can look precise even when it misses frequently. We show the coverage count and keep warning delivery disabled.

## What comes next

We need the original training code to confirm reconstructed transformations, independent flood-season tests, gauge comparisons and locally validated thresholds. The project cannot determine which settlements will flood. Our goal is to help teams ask better questions about the evidence before acting.

## Walkthrough

| Time | What to look for |
| --- | --- |
| 0:00 | The journey from headwaters to downstream communities |
| 0:07 | River selection, terrain and model locations |
| 0:21 | Upstream relationships and weather inputs |
| 0:28 | Forecast, persistence and the experimental range |
| 0:42 | Six model estimates and the Ridge calculation |
| 0:49 | Dated public results and simulated warnings |

[Model methodology](MODEL_GUIDE.md) · [Earlier Singati benchmark](BENCHMARK.md) · [Map and photography credits](https://sushan2589.github.io/Flood-AI/about.html#sources)
