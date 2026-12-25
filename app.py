"""Flood AI overview — local demonstration only."""
import base64
import re
from pathlib import Path

import streamlit as st

from charts import STATIONS, basin, hydrograph

st.set_page_config(page_title="Overview · Flood AI", page_icon="🌊", layout="wide")
st.html(Path(__file__).parent / "assets/style.css")


def illustrated_html(markup):
    """Embed local SVG artwork as images so HTML sanitization preserves it."""
    def embed(match):
        svg = match.group().replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
        svg = svg.replace("currentColor", "white")
        width = re.search(r'width="([^"]+)"', svg)[1]
        data = base64.b64encode(svg.encode()).decode()
        return f'<img alt="" width="{width}" src="data:image/svg+xml;base64,{data}">'

    st.html(re.sub(r"<svg .*?</svg>", embed, markup, flags=re.S))


@st.dialog("Singati · 24h forecast")
def forecast():
    st.info("Demo data only · 19 Jul 2026, 08:00 NPT")
    st.metric("Projected discharge", "475 m³/s", "+55 m³/s", delta_color="off")
    st.write("The sample forecast exceeds the watch level of 450 m³/s. "
             "Its range of 440–520 m³/s crosses the danger level of 500 m³/s.")
    st.caption("These fictional thresholds and values are for interface testing only.")


with st.sidebar:
    illustrated_html("""
    <div class="brand">
    <svg width="134" height="72" viewBox="0 0 134 72" aria-hidden="true">
    <path fill="white" d="M1 55L39 17 47 22 68 1 86 18 96 13 133 46 96 24 91 30 70 14 80 34 66 26 43 40 49 29Z"/>
    <path fill="#2cdbef" d="M74 37Q148 41 86 53Q54 60 93 71Q13 65 75 50Q121 41 74 37"/>
    </svg><br>Flood AI</div>
    <nav><small>MONITORING</small>
    <a target="_self" href="#overview"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 10L12 3L21 10V21H15V14H9V21H3Z"/></svg>Overview</a>
    <a target="_self" href="#basin"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 5L9 2L15 5L22 2V19L15 22L9 19L2 22ZM9 2V19M15 5V22"/></svg>River map</a>
    <a target="_self" href="#forecast"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 18L9 11L13 15L22 6M15 6H22V13"/></svg>Forecast</a>
    <a target="_self" href="#stations"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 8V8.1M12 12L7 22M12 12L17 22M8 4Q4 8 8 12M16 4Q20 8 16 12"/></svg>Stations</a>
    <a target="_self" href="#alerts"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 18H20L18 14V9A6 6 0 0 0 6 9V14ZM10 21H14"/></svg>Alerts</a>
    </nav>""")
    st.divider()
    st.caption("Illustrative data only. No live monitoring or notifications.")

title, refresh = st.columns([4, 1], vertical_alignment="center")
title.html("""<div id="overview">Overview <span>Demo data</span></div>
<div class="location">Tamakoshi Basin, Nepal · Singati · 18 Jul 2026, 08:00 NPT</div>""")
if refresh.button("Refresh", icon=":material/refresh:", width="stretch"):
    st.toast("Demo reloaded · Same fixed sample data")

with st.container(key="watch"):
    message, action = st.columns([4, 1], vertical_alignment="center")
    message.html('<div class="warning"><b>⚠ &nbsp; Watch</b> Tomorrow’s projected flow is approaching the danger threshold.</div>')
    if action.button("View forecast →", width="stretch"):
        forecast()

illustrated_html("""
<div class="metrics">
<div>Current discharge<strong>420 <em>m³/s</em>
<svg width="31%" viewBox="0 0 100 28"><path d="M1 26L12 19 23 21 38 12 51 18 65 16 77 5 87 10 99 2" stroke="#1460fa" stroke-width="3" fill="none"/></svg></strong>
<span><b>+12%</b> since yesterday</span></div>
<div>24h forecast<strong>475 <em>m³/s</em></strong><span>Range 440–520 m³/s</span></div>
<div>Flood probability<strong>42%</strong><div class="meter"></div></div>
<div>Rainfall<strong>36 <em>mm</em><i>▂▃▅▅▂▇█▅▂</i></strong><span>Last 24 hours</span></div>
</div>""")

chart, terrain = st.columns([1.25, 1])
with chart.container(key="flow"):
    st.html('<h2 id="forecast">River discharge</h2>')
    st.plotly_chart(hydrograph(), theme=None, config={"displaylogo": False})
with terrain.container(key="map"):
    st.html('<h2 id="basin">Basin overview <small>Illustration</small></h2>')
    st.plotly_chart(basin(), theme=None, config={"displaylogo": False})

stations, alerts = st.columns([1.05, 1])
rows = "".join(
    f'<tr><td>{name}</td><td>{flow}</td><td>{"↗" if trend == "Rising" else "→"} {trend}</td>'
    f'<td><span class="{status}">{status}</span></td></tr>'
    for name, flow, trend, status, *_ in STATIONS
)
stations.html(f"""<section class="panel"><h2 id="stations">Monitoring stations</h2>
<table><thead><tr><th>Station</th><th>Flow (m³/s)</th><th>Trend</th><th>Status</th></tr></thead>
<tbody>{rows}</tbody></table></section>""")
alerts.html("""<section class="panel"><h2 id="alerts">Recent alerts</h2>
<div class="event"><time>07:45</time>⚠ &nbsp; Watch issued at Singati</div>
<div class="event"><time>06:30</time>☂ &nbsp; Rainfall increased</div></section>""")
st.caption("Demo only · All readings, forecasts, station locations and alerts are fictional. No live warnings.")
