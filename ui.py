"""Shared presentation for the local dashboard."""
import base64
import re

import streamlit as st

from charts import hydrograph
from demo import (DANGER, EVENTS, FLOWS, FORECAST, HIGH, LOW, NOW,
                  PROBABILITY, RAIN, STATIONS, TOMORROW, WATCH)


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
    st.info(f"Demo data only · {TOMORROW:%d %b %Y, %H:%M} NPT")
    st.metric("Projected discharge", f"{FORECAST} m³/s", f"{FORECAST-FLOWS[-1]:+} m³/s", delta_color="off")
    st.write(f"The sample forecast exceeds the watch level of {WATCH} m³/s. "
             f"Its range of {LOW}–{HIGH} m³/s crosses the danger level of {DANGER} m³/s.")
    st.caption("These fictional thresholds and values are for interface testing only.")


def header(name, location="Singati"):
    title, refresh = st.columns([4, 1], vertical_alignment="center")
    title.html(f"""<div id="overview">{name} <span>Demo data</span></div>
    <div class="location">Tamakoshi Basin, Nepal · {location} · {NOW:%d %b %Y, %H:%M} NPT</div>""")
    if refresh.button("Refresh", icon=":material/refresh:", width="stretch"):
        st.toast("Demo reloaded · Same fixed sample data")


def metrics():
    illustrated_html(f"""
    <div class="metrics">
    <div>Current discharge<strong>{FLOWS[-1]} <em>m³/s</em>
    <svg width="31%" viewBox="0 0 100 28"><path d="M1 26L12 19 23 21 38 12 51 18 65 16 77 5 87 10 99 2" stroke="#1460fa" stroke-width="3" fill="none"/></svg></strong>
    <span><b>{FLOWS[-1]/FLOWS[-5]-1:+.0%}</b> since yesterday</span></div>
    <div>24h forecast<strong>{FORECAST} <em>m³/s</em></strong><span>Range {LOW}–{HIGH} m³/s</span></div>
    <div>Flood probability<strong>{PROBABILITY}%</strong><div class="meter" style="--risk:{PROBABILITY}%"></div></div>
    <div>Rainfall<strong>{RAIN} <em>mm</em><i>▂▃▅▅▂▇█▅▂</i></strong><span>Last 24 hours</span></div>
    </div>""")


def station_table():
    rows = "".join(
        f'<tr><td>{name}</td><td>{flow}</td><td>{"↗" if trend == "Rising" else "→"} {trend}</td>'
        f'<td><span class="{status}">{status}</span></td></tr>'
        for name, flow, trend, status, *_ in STATIONS
    )
    st.html(f"""<section class="panel"><h2 id="stations">Monitoring stations</h2>
    <table><thead><tr><th>Station</th><th>Flow (m³/s)</th><th>Trend</th><th>Status</th></tr></thead>
    <tbody>{rows}</tbody></table></section>""")


def recent_alerts():
    events = "".join(
        f'<div class="event"><time>{time}</time>{icon} &nbsp; {message}</div>'
        for time, icon, message in EVENTS
    )
    st.html(f'<section class="panel"><h2 id="alerts">Recent alerts</h2>{events}</section>')


def discharge():
    figure = hydrograph()
    if st.context.theme.type == "dark":
        figure.update_layout(template="plotly_dark", font_color="#edf4ff")
        figure.update_traces(line_color="#79baff", selector=dict(name="Observed"))
        for annotation, color in zip(figure.layout.annotations, ["#ffca66", "#ff8787"]):
            annotation.font.color = color
    figure.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(figure, theme=None, config={"displaylogo": False})
