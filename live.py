"""Streamlit presentation for a complete Open-Meteo snapshot."""
from datetime import datetime, timezone

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from services import telemetry

ATTRIBUTION = ("[Open-Meteo](https://open-meteo.com/) · "
               "[GloFAS](https://global-flood.emergency.copernicus.eu/) · "
               "Daily model estimates, not gauge measurements. No operational warnings.")


def source():
    """Cache a whole result per session. Never combine data from different attempts."""
    if st.sidebar.button("Refresh source", icon=":material/refresh:"):
        st.session_state.pop("last_request", None)
    now = datetime.now(timezone.utc)
    cached = st.session_state.get("last_request")
    if cached:
        stamp, snapshot, reason = cached
        ttl = 1800 if snapshot else 60
        if stamp.date() == now.date() and 0 <= (now-stamp).total_seconds() < ttl:
            return snapshot, reason
    with st.spinner("Checking Open-Meteo…"):
        snapshot, reason = telemetry.load()
    st.session_state.last_request = (now, snapshot, reason)
    return snapshot, reason


def heading(title, snap):
    local = snap.fetched.astimezone(telemetry.NPT)
    st.html(f'<div id="overview">{title} <span>Open-Meteo</span></div>'
            f'<div class="location">Tamakoshi Basin · Daily estimates in UTC · '
            f'Retrieved {local:%d %b %Y, %H:%M} NPT</div>')
    st.caption(ATTRIBUTION)


def stations(snap):
    st.subheader("Site estimates")
    st.dataframe(pd.DataFrame({
        "Location": list(snap.flow),
        "Yesterday (m³/s)": [q[-3] for q in snap.flow.values()],
        "Today (m³/s)": [q[-2] for q in snap.flow.values()],
        "Tomorrow (m³/s)": [q[-1] for q in snap.flow.values()],
    }), hide_index=True)


def outlook(snap, detailed=False):
    site = "Singati"
    if detailed:
        site = st.selectbox("Forecast location", list(snap.flow), index=1)
    q = snap.flow[site]
    st.subheader(f"{site} · {snap.today:%d %b %Y} UTC")
    a, b, c, d = st.columns(4)
    a.metric("Today · m³/s", f"{q[-2]:.2f}", border=True)
    b.metric("Tomorrow · m³/s", f"{q[-1]:.2f}", f"{q[-1]-q[-2]:+.2f} vs today",
             delta_color="off", border=True)
    c.metric("Singati rain · mm", f"{snap.rain[-1]:.1f}", border=True)
    d.metric("Soil moisture", "Unavailable" if snap.soil is None else f"{snap.soil:.1f}%", border=True)
    st.caption(f"Singati weather · {snap.days[-3]:%d %b} UTC · Daily precipitation and "
               f"soil moisture at 23:00 (27–81 cm depth) · {snap.low:.1f} to {snap.high:.1f} °C")
    with st.container(border=True):
        st.subheader("Daily discharge")
        fig = go.Figure()
        for span, name, color, dash in [
            (slice(None, -2), "Past estimates", "#397ff1", "solid"),
            (slice(-3, None), "Outlook", "#0eaa98", "dash"),
        ]:
            fig.add_scatter(x=snap.days[span], y=q[span], name=name,
                            mode="lines+markers", line=dict(color=color, dash=dash))
        fig.update_layout(height=320, yaxis_title="m³/s", legend_orientation="h",
                          margin=dict(l=12, t=10, b=5, r=16))
        st.plotly_chart(fig, config={"displaylogo": False})
    st.info("Flood probability and warning thresholds are unavailable for these estimates.")
    stations(snap)
