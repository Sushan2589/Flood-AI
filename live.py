"""Streamlit presentation for a complete Open-Meteo snapshot."""
from datetime import datetime, timezone

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from charts import basin, station_map
from demo import STATIONS
from services.basins import SITES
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
    change = q[-1]-q[-2]
    trend = "Rising" if change > 0 else "Falling" if change < 0 else "Steady"
    st.html(f'<div class="trend"><div><strong>{site} · {trend}</strong>'
            f'<br>Daily flow outlook for {snap.today:%d %b %Y} UTC</div>'
            f'<div><strong>{change:+.2f} m³/s</strong><br>Tomorrow vs today</div></div>')
    with st.container(key="live_metrics"):
        a, b, c, d = st.columns(4)
    a.metric("Today · m³/s", f"{q[-2]:.2f}", border=True)
    b.metric("Tomorrow · m³/s", f"{q[-1]:.2f}", border=True)
    c.metric("Singati rain · mm", f"{snap.rain[-1]:.1f}", border=True)
    d.metric("Soil moisture", "Unavailable" if snap.soil is None else f"{snap.soil:.1f}%", border=True)
    st.caption(f"Singati weather · {snap.days[-3]:%d %b} UTC · Daily precipitation and "
               f"soil moisture at 23:00 (27–81 cm depth) · {snap.low:.1f} to {snap.high:.1f} °C")
    chart, terrain = st.columns([1.25, 1]) if not detailed else (st, None)
    if terrain:
        with terrain.container(border=True):
            st.subheader("Basin illustration")
            st.plotly_chart(basin(map_rows(snap)).update_layout(height=320), theme=None)
    with chart.container(border=True):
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
    st.caption("No flood probability or warning threshold is assigned to these grid estimates.")
    if detailed and site == "Singati":
        from model_panel import panel
        panel(snap)
    stations(snap)


def map_rows(snap):
    rows = []
    for name, *_, x, y in STATIONS:
        q = snap.flow[name]
        trend = "Rising" if q[-2] > q[-3] else "Falling" if q[-2] < q[-3] else "Steady"
        rows.append((name, q[-2], trend, "Modeled", x, y))
    return rows


def select_marker():
    points = st.session_state.live_map.selection.points
    if points:
        st.session_state.live_site = points[-1]["customdata"]


def river_map(snap):
    rows = map_rows(snap)
    controls, choices = st.columns([2, 1])
    view = controls.radio("Map layer", ["Site coordinates", "Terrain illustration"], horizontal=True)
    site = choices.selectbox("Location", list(SITES), index=1, key="live_site")
    chart, info = st.columns([2, 1])
    with chart:
        if view == "Site coordinates":
            labels = st.checkbox("Show station names", value=True)
            fig = station_map(site, st.context.theme.type == "dark", labels, rows)
            st.plotly_chart(fig, key="live_map", on_select=select_marker,
                            selection_mode="points", theme=None)
            st.caption("Select a location to explore the nearest modeled river cell.")
        else:
            st.plotly_chart(basin(rows).update_layout(height=460), theme=None)
            st.caption("Illustration only. The river and markers are not georeferenced.")
    with info.container(border=True):
        lat, lon, kind, path = SITES[site]
        q = snap.flow[site]
        st.subheader(site)
        st.caption(kind)
        st.metric("Today · m³/s", f"{q[-2]:.2f}", f"{q[-2]-q[-3]:+.2f} vs yesterday",
                  delta_color="off")
        st.metric("Tomorrow · m³/s", f"{q[-1]:.2f}")
        st.write(f"{lat}° N · {lon}° E")
        st.link_button("DHM site record ↗", f"https://www.dhm.gov.np/hydrology/{path}")
        st.caption("The model grid may represent a different stream than the local gauge.")
    stations(snap)


def daily_frame(snap, site, count):
    return pd.DataFrame({
        "Date (UTC)": snap.days[:-2],
        "Location": site,
        "Discharge (m³/s)": snap.flow[site][:-2],
        "Singati precipitation (mm)": snap.rain,
        "Source": "Open-Meteo / GloFAS",
    }).tail(count)


def history(snap):
    left, right = st.columns(2)
    site = left.selectbox("Location", list(snap.flow), index=1)
    count = right.radio("Completed UTC days", [3, 7], index=1, horizontal=True)
    frame = daily_frame(snap, site, count)
    dates, _, discharge, rain, _ = frame.columns
    a, b, c = st.columns(3)
    a.metric("Peak daily flow", f"{frame[discharge].max():.2f} m³/s", border=True)
    b.metric("Mean daily flow", f"{frame[discharge].mean():.2f} m³/s", border=True)
    c.metric("Singati precipitation", f"{frame[rain].sum():.1f} mm", border=True)
    st.subheader(f"{site} · Daily discharge (m³/s)")
    st.line_chart(frame, x=dates, y=discharge, height=245)
    st.subheader("Singati · Precipitation (mm)")
    st.bar_chart(frame, x=dates, y=rain, color="#109e96", height=190)
    st.download_button("Download filtered CSV", frame.to_csv(index=False).encode("utf-8-sig"),
                       f"open-meteo-{site}-{count}d.csv", "text/csv")
    st.dataframe(frame.iloc[::-1], hide_index=True)
