"""Offline exploration of the three demo sites."""
import streamlit as st

from charts import basin, station_map
from demo import STATIONS
from services.basins import SITES
from ui import header, station_table

header("River map", "Dolakha")
st.caption("DHM site coordinates · Fictional station readings · No live data")
if "site" not in st.session_state:
    st.session_state.site = "Singati"


def pick_marker():
    points = st.session_state.site_map.selection.points
    if points:
        st.session_state.site = points[-1]["customdata"]


controls, details = st.columns([2, 1])
with controls:
    view = st.radio("Map layer", ["Site coordinates", "Terrain illustration"], horizontal=True)
with details:
    site = st.selectbox("Station", list(SITES), key="site")

chart, info = st.columns([2, 1])
with chart:
    if view == "Site coordinates":
        labels = st.checkbox("Show station names", value=True)
        st.plotly_chart(station_map(site, st.context.theme.type == "dark", labels),
                        key="site_map", on_select=pick_marker, selection_mode="points",
                        theme=None, config={"displaylogo": False})
        st.caption("Select a marker or use the station list. Drag to pan. Double-click to reset.")
    else:
        st.plotly_chart(basin().update_layout(height=460), theme=None)
        st.caption("Artistic illustration only. The river and markers are not georeferenced.")

with info.container(border=True):
    lat, lon, kind, path = SITES[site]
    _, flow, trend, status, *_ = next(row for row in STATIONS if row[0] == site)
    st.subheader(site)
    st.caption(kind)
    st.badge(status, color="orange" if status == "Watch" else "green")
    st.metric("Demo discharge", f"{flow} m³/s")
    st.write(f"Trend · {trend}")
    st.write(f"{lat}° N · {lon}° E")
    st.link_button("DHM site record ↗", f"https://www.dhm.gov.np/hydrology/{path}")
    if site == "Singati":
        st.caption("This is a rainfall site. The sample flow is fictional.")
station_table()
