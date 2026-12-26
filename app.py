"""Flood AI overview — local demonstration only."""
from pathlib import Path

import streamlit as st

from ui import forecast, header, illustrated_html, metrics, recent_alerts, station_table
from charts import basin, hydrograph

st.set_page_config(page_title="Overview · Flood AI", page_icon="🌊", layout="wide")
st.html(Path(__file__).parent / "assets/style.css")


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

header("Overview")

with st.container(key="watch"):
    message, action = st.columns([4, 1], vertical_alignment="center")
    message.html('<div class="warning"><b>⚠ &nbsp; Watch</b> Tomorrow’s projected flow is approaching the danger threshold.</div>')
    if action.button("View forecast →", width="stretch"):
        forecast()

metrics()

chart, terrain = st.columns([1.25, 1])
with chart.container(key="flow"):
    st.html('<h2 id="forecast">River discharge</h2>')
    st.plotly_chart(hydrograph(), theme=None, config={"displaylogo": False})
with terrain.container(key="map"):
    st.html('<h2 id="basin">Basin overview <small>Illustration</small></h2>')
    st.plotly_chart(basin(), theme=None, config={"displaylogo": False})

stations, alerts = st.columns([1.05, 1])
with stations:
    station_table()
with alerts:
    recent_alerts()
st.caption("Demo only · All readings, forecasts, station locations and alerts are fictional. No live warnings.")
