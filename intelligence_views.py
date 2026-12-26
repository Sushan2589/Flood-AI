"""Interactive comparisons on paired target dates."""
import plotly.graph_objects as go
import streamlit as st

from services.comparison import CANDIDATES, ROOT, detection, flags, performance, read_holdout
from services.learning import THRESHOLD


@st.cache_data(show_spinner=False, max_entries=2)
def cached_results(modified):
    return read_holdout(ROOT/"holdout.csv")


def historical():
    try:
        data = cached_results((ROOT/"holdout.csv").stat().st_mtime_ns)
    except (OSError, ValueError, KeyError):
        st.warning("Daily results unavailable. Run download_history.py and benchmark.py to rebuild the local holdout.")
        st.markdown("**Published 2023–2025 results** · MAE in m³/s")
        st.bar_chart({"Model": ["Persistence", "Reference", "ExtraTrees"],
                      "MAE": [.1584, .2784, .1441]}, x="Model", y="MAE", height=260)
        return
    period, mode = st.columns([1, 2])
    year = period.selectbox("Test period", ["2023–2025", "2023", "2024", "2025"])
    if year.isdecimal():
        data = data.loc[year]
    section = mode.radio("Analysis", ["Discharge", "High-flow detection"], horizontal=True)
    if section == "High-flow detection":
        high_flow(data)
    else:
        comparison(data)


def comparison(data):
    candidate = st.selectbox("Compare with reference and persistence", CANDIDATES)
    stats = performance(data)
    gap = (data[candidate]-data.Reference).abs()
    a, b, c, d = st.columns(4)
    for col, name in zip((a, b, c), (candidate, "Reference", "Persistence")):
        col.metric(f"{name} MAE", f"{stats.loc[name, 'MAE']:.3f}", border=True)
    d.metric("Mean disagreement", f"{gap.mean():.3f}", border=True)
    with st.container(border=True):
        st.subheader("Modeled target and next-day predictions")
        fig = go.Figure()
        for key, label, color, dash in [
            ("actual", "Modeled target", "#8795ac", "solid"),
            ("Reference", "Reference", "#df8721", "dot"),
            (candidate, candidate, "#1677ed", "solid"),
            ("Persistence", "Persistence", "#0da391", "dash"),
        ]:
            fig.add_scatter(x=data.index, y=data[key], name=label,
                            line=dict(color=color, width=2, dash=dash),
                            visible="legendonly" if key == "Persistence" else True)
        fig.add_hline(y=THRESHOLD, line_dash="dash", line_color="#d75050", line_width=1)
        fig.update_layout(hovermode="x unified", height=410, yaxis_title="m³/s",
                          legend=dict(orientation="h", y=1.15), xaxis_rangeslider_thickness=.12,
                          xaxis_rangeslider_visible=True, margin=dict(t=45, l=8, r=14, b=10))
        st.plotly_chart(fig, config={"displaylogo": False})
        st.caption("Drag the range handles to zoom. The dashed red line marks the reference threshold. "
                   "Metrics use the full selected period.")
    st.subheader("Performance by model")
    st.dataframe(stats.round(4))
    st.caption("MAE is mean absolute error. RMSE puts more weight on large errors. "
               "Positive bias indicates overestimation. High-flow MAE uses target days at or above 6.69 m³/s.")
    st.subheader("Largest disagreements")
    st.caption("Absolute difference between the candidate and reference predictions, not an uncertainty interval.")
    table = data[["actual", candidate, "Reference", "Persistence"]].copy()
    table["Gap"] = gap
    table.index = table.index.date
    st.dataframe(table.nlargest(10, "Gap").rename(columns={"actual": "Target"}).round(3))


def high_flow(data):
    observed, rules = flags(data)
    st.subheader(f"{observed.sum()} high-flow days out of {len(data):,}")
    st.caption("A day is flagged at 6.69 m³/s predicted discharge or a classifier score of 60% or more. "
               "Persistence uses the previous day’s flow. Counts are days, not separate floods.")
    table = detection(data)
    st.bar_chart(table, stack=False, color=["#109e96", "#d75050", "#e49a26"], height=270)
    st.dataframe(table)
    left, right = st.columns(2)
    rule = left.selectbox("Inspect rule", list(rules), index=2)
    outcome = right.selectbox("Outcome", ["Missed", "False flags", "Hits"])
    flagged = rules[rule]
    mask = {"Missed": observed & ~flagged, "False flags": ~observed & flagged,
            "Hits": observed & flagged}[outcome]
    model, score = {"Reference": ("Reference", "score_Reference"),
                    "ExtraTrees + LightGBM": ("ExtraTrees", "score_LightGBM"),
                    "Persistence": ("Persistence", "score_Persistence")}[rule]
    subset = data.loc[mask, ["actual", model]].rename(columns={"actual": "Target"}).copy()
    if rule != "Persistence":
        subset["Score (%)"] = data.loc[mask, score]*100
    subset.index = subset.index.date
    if subset.empty:
        st.info("No matching days for this period.")
    else:
        st.dataframe(subset.round(3))



@st.cache_resource(show_spinner=False)
def _candidates(version):
    from services.candidates import load
    from threading import Lock
    return Lock(), load()


def local_bundle():
    from services.candidates import FILE
    try:
        return _candidates(FILE.stat().st_mtime_ns)
    except FileNotFoundError:
        st.info("Local candidates missing. See the retraining steps in README.md.")
    except ImportError:
        st.info("Install requirements-model.txt to load the local estimators.")
    except Exception:
        st.error("The local bundle failed verification. See the trusted model setup in README.md.")
    return None


def feature_view():
    from services.candidates import importance
    resource = local_bundle()
    if not resource:
        return
    lock, bundle = resource
    options = {"ExtraTrees · discharge": ("flow", "ExtraTrees"),
               "LightGBM · discharge": ("flow", "LightGBM"),
               "LightGBM · high flow": ("event", "LightGBM")}
    left, right = st.columns(2)
    task, name = options[left.selectbox("Estimator", list(options))]
    count = right.slider("Top features", 5, 20, 10)
    with lock:
        weights = importance(bundle, task, name)
    top = weights.head(count).sort_values()
    method = "impurity reduction" if name == "ExtraTrees" else "split gain"
    st.subheader(f"Top {count} features · {top.sum():.1f}% of total {method}")
    fig = go.Figure(go.Bar(x=top.values, y=top.index.str.replace("_", " "), orientation="h",
                           marker_color="#2884da", texttemplate="%{x:.2f}%", textposition="auto"))
    fig.update_layout(height=105+count*33, margin=dict(t=5, b=15, l=10, r=20),
                      xaxis_title="Share of total importance (%)", yaxis_automargin=True)
    st.plotly_chart(fig, config={"displayModeBar": False})
    st.caption("Global training importance, not a causal explanation or an attribution for a single day. "
               "Correlated features can share importance. Compare ranks within one estimator.")
    with st.expander("Feature guide"):
        st.write("Main is the Singati grid cell. Upper is Gongar, lower is Lower Tamakoshi, "
                 "and glacier is Tsho Rolpa. Mean3 and mean7 are trailing daily averages. "
                 "Change is the latest daily difference. Peak7 is the seven-day maximum.")


def current():
    import logging
    from datetime import datetime, timezone
    from services import ensemble, model_inputs
    from services.candidates import estimates
    from model_panel import _resource

    today = datetime.now(timezone.utc).date()
    st.caption("Reference coordinates only · Estimates for today from the previous seven completed UTC days. "
               "This comparison does not replace the main forecast or send alerts.")
    if st.session_state.get("demo_mode", False):
        st.info("Switch off Use demo data to request current inputs.")
        return
    if st.button("Compare current estimates", type="primary"):
        st.session_state.pop("paired_estimates", None)
        resource = local_bundle()
        if not resource:
            return
        with st.spinner("Loading both model bundles and checking four reference locations…"):
            try:
                lock, bundle = resource
                ref_lock, reference = _resource()
                rows = model_inputs.history(today)
                with lock:
                    flows, score = estimates(bundle, rows)
                with ref_lock:
                    result = ensemble.predict(reference, [rows])[0]
                flows.update(Reference=result.flow, Persistence=rows[-1].main)
                st.session_state.paired_estimates = (today, flows, score, result.score)
            except FileNotFoundError:
                st.info("The trusted reference bundle is missing. See README.md.")
            except Exception:
                logging.exception("Paired comparison failed")
                st.error("No comparison produced. Check the model setup and input feeds.")
    saved = st.session_state.get("paired_estimates")
    if not saved or saved[0] != today:
        return
    _, flows, score, reference_score = saved
    st.subheader(f"{today:%d %b %Y} UTC · Singati")
    a, b, c = st.columns(3)
    a.metric("ExtraTrees · m³/s", f"{flows['ExtraTrees']:.3f}", border=True)
    b.metric("Reference · m³/s", f"{flows['Reference']:.3f}", border=True)
    c.metric("Absolute gap · m³/s", f"{abs(flows['ExtraTrees']-flows['Reference']):.3f}", border=True)
    st.bar_chart({"Model": list(flows), "Flow (m³/s)": list(flows.values())},
                 x="Model", y="Flow (m³/s)", height=300)
    st.write(f"High-flow scores · LightGBM **{score:.2%}** · Reference **{reference_score:.2%}**")
    st.caption("The latest seven days use the live weather feed. Training used archived weather. "
               "Differences across these sources can affect model behavior.")
