import plotly.graph_objects as go
import streamlit as st

from demo import DANGER, FORECAST, PROBABILITY, SCENARIOS, WATCH, level
from ui import header

header("Simulator")
st.info("What-if exercise only. Adjust assumed values to test the demo rules. No forecast or notification is generated.")
controls, results = st.columns([1, 1.55])
with controls.container(border=True):
    st.subheader("Scenario")
    preset = st.selectbox("Starting point", list(SCENARIOS))
    initial_flow, initial_prob = SCENARIOS[preset]
    flow = st.number_input("Assumed 24h discharge (m³/s)", 0, 2000, initial_flow, step=5,
                           key=f"flow_{preset}")
    probability = st.slider("Assumed flood probability (%)", 0, 100, initial_prob,
                            key=f"prob_{preset}")
    if st.button("Reset assumptions"):
        del st.session_state[f"flow_{preset}"]
        del st.session_state[f"prob_{preset}"]
        st.rerun()
    st.caption("Inputs are independent. The slider does not estimate probability from discharge.")

with results.container(border=True):
    status = level(flow, probability)
    st.subheader(f"Simulation · {status}")
    a, b = st.columns(2)
    a.metric("Discharge", f"{flow} m³/s", f"{flow-FORECAST:+} vs baseline", delta_color="off")
    b.metric("Probability", f"{probability}%", f"{probability-PROBABILITY:+} points", delta_color="off")
    fig = go.Figure(go.Bar(x=["Baseline", "Scenario"], y=[FORECAST, flow],
                           marker_color=["#849abd", "#109e96"], width=.44))
    for limit, label, color in [(WATCH, "Watch", "#d99017"), (DANGER, "Danger", "#e45252")]:
        fig.add_hline(y=limit, line_dash="dash", line_color=color,
                      annotation_text=f"{label} {limit}", annotation_position="top left")
    fig.update_layout(height=285, yaxis_title="m³/s", yaxis_range=[0, max(DANGER, flow, FORECAST)*1.2],
                      margin=dict(t=14, l=5, r=5, b=5))
    st.plotly_chart(fig, config={"displayModeBar": False})
    st.write(f"Flow rule **{level(flow)}** · Probability rule **{level(0, probability)}**")
    st.caption("The higher of the two categories determines the simulation status.")
