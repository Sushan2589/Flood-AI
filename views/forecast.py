import streamlit as st

import demo as data
from ui import discharge, header, metrics

header("Forecast")
metrics()
chart, summary = st.columns([1.7, 1])
with chart.container(border=True):
    st.subheader("Discharge outlook")
    discharge()
    st.caption("The diamond is the only forecast point. The vertical bar shows the sample range.")
with summary.container(border=True):
    st.subheader(f"{data.TOMORROW:%d %b · %H:%M} NPT")
    status = data.level(data.FORECAST, data.PROBABILITY)
    st.badge(status, color={"Normal": "green", "Watch": "orange", "Alert": "red"}[status])
    st.metric("Change over 24 hours", f"{data.FORECAST-data.FLOWS[-1]:+} m³/s")
    for label, limit in [("Watch", data.WATCH), ("Danger", data.DANGER)]:
        st.write(f"**{label} · {limit} m³/s**")
        st.caption(f"Forecast minus threshold: {data.FORECAST-limit:+} m³/s")
    if data.LOW < data.DANGER <= data.HIGH:
        st.warning("The sample range includes flows above the danger threshold.")

st.subheader("Basin conditions")
for col, (label, value) in zip(st.columns(3), [
    ("Upstream · Gongar", f"{data.STATIONS[0][1]} m³/s"),
    ("Soil moisture", f"{data.SOIL}%"),
    ("Rainfall · 24 hours", f"{data.RAIN} mm"),
]):
    col.metric(label, value, border=True)
with st.expander("How to read this demo"):
    st.write(f"Watch starts at {data.WATCH} m³/s or {data.WATCH_PROB}% probability. "
             f"Alert starts at {data.DANGER} m³/s or {data.ALERT_PROB}%. "
             "The higher category wins. These thresholds apply to the Singati demo only.")
    st.write("The probability and range are fictional examples. No model has been run "
             "and the interval has no validated coverage.")
