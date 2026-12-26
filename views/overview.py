import streamlit as st

from charts import basin
from ui import discharge, forecast, header, metrics, recent_alerts, station_table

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
    discharge()
with terrain.container(key="map"):
    st.html('<h2 id="basin">Basin overview <small>Illustration</small></h2>')
    st.plotly_chart(basin(), theme=None, config={"displaylogo": False})

stations, alerts = st.columns([1.05, 1])
with stations:
    station_table()
with alerts:
    recent_alerts()
