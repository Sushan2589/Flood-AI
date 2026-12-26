"""Shared navigation for the fictional Tamakoshi demo."""
from pathlib import Path

import streamlit as st

from ui import illustrated_html

st.set_page_config(page_title="Flood AI", page_icon="🌊", layout="wide")
st.html(Path(__file__).parent / "assets/style.css")
dark = st.context.theme.type == "dark"
surface, accent = ("#162033", "#77b5ff") if dark else ("#fff", "#145af5")
st.html(f"<style>:root {{--card-bg:{surface}; --accent:{accent}}}</style>")
routes = [
    st.Page(f"pages/{slug}.py", title=title, icon=f":material/{icon}:")
    for slug, title, icon in [
        ("overview", "Overview", "home"),
        ("river_map", "River map", "map"),
        ("forecast", "Forecast", "show_chart"),
        ("history", "History", "history"),
        ("simulator", "Simulator", "science"),
        ("alerts", "Alerts", "notifications"),
    ]
]
page = st.navigation(routes, position="hidden")
with st.sidebar:
    illustrated_html("""
    <div class="brand">
    <svg width="134" height="72" viewBox="0 0 134 72" aria-hidden="true">
    <path fill="white" d="M1 55L39 17 47 22 68 1 86 18 96 13 133 46 96 24 91 30 70 14 80 34 66 26 43 40 49 29Z"/>
    <path fill="#2cdbef" d="M74 37Q148 41 86 53Q54 60 93 71Q13 65 75 50Q121 41 74 37"/>
    </svg><br>Flood AI</div>
    """)
    for index, route in enumerate(routes):
        if index in (0, 4):
            st.caption("MONITORING" if index == 0 else "INTELLIGENCE")
        st.page_link(route)
    st.divider()
    st.caption("Choose light or dark under ⋮ → Settings.")
    st.caption("Demo only · No live monitoring or notifications.")

page.run()
st.caption("Fictional readings and alerts · No live warnings")
