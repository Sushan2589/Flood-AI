"""National overview, isolated from the Tamakoshi-only inference inputs."""
import json
from datetime import datetime, timezone
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from services import national
from services.basins import RIVERS
from services.telemetry import NPT


def source():
    if st.session_state.get("demo_mode"):
        return national.demo()
    cached = st.session_state.get("network")
    now = datetime.now(timezone.utc)
    if not st.sidebar.button("Refresh network") and cached:
        stamp, result = cached
        ttl = 60 if result.fictional or len(result.flow) < len(national.site_index()) else 1800
        if stamp.date() == now.date() and 0 <= (now-stamp).total_seconds() < ttl:
            return result
    with st.spinner("Checking river sites…"):
        result = national.load()
    st.session_state.network = (now, result)
    return result


def select_river():
    points = st.session_state.national_map.selection.points
    if points and points[-1].get("customdata") in RIVERS:
        st.session_state.river_choice = points[-1]["customdata"]


def figure(network, selected, dark=False):
    outline = Path(__file__).parent / "assets/nepal.json"
    x, y = zip(*json.loads(outline.read_text()))
    fig = go.Figure()
    fig.add_scatter(x=x, y=y, mode="lines", fill="toself", fillcolor="rgba(52,149,207,.17)",
                    line=dict(color="#629ac3", width=1.4), hoverinfo="skip")
    for name, river in RIVERS.items():
        site = river.primary
        lat, lon, *_ = river.sites[site]
        q = network.flow.get(site)
        label = f"{q[-2]:,.2f} m³/s" if q else "Unavailable"
        active = name == selected
        fig.add_scatter(x=[lon], y=[lat], mode="markers+text", text=[name],
                        textposition="bottom center" if name in ("West Rapti", "Bagmati") else "top center",
                        marker=dict(size=20 if active else 13, line=dict(width=2, color="white"),
                                    color="#8793a7" if not q else "#266bf0" if active else "#009e94"),
                        customdata=[name], hovertemplate=f"{site} · {label}<extra></extra>")
    fig.update_layout(height=340, showlegend=False, margin=dict(l=4,r=4,t=8,b=8),
                      font_color="#e1ecff" if dark else "#173758", dragmode="pan",
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    fig.update_xaxes(visible=False, range=[79.8,88.5])
    fig.update_yaxes(visible=False, range=[26.1,30.65], scaleanchor="x", scaleratio=1.13)
    return fig


def render():
    net = source()
    badge = "Fictional demo" if net.fictional else "Open-Meteo"
    st.html(f'<div id="overview">National overview <span>{badge}</span></div>')
    if net.fictional:
        if not st.session_state.get("demo_mode"):
            st.warning("Network unavailable. Showing fictional demo data. Use Refresh network to retry.")
        st.caption("Fictional snapshot · 18 July 2026 · No live warnings")
    else:
        st.caption(f"Retrieved {net.fetched.astimezone(NPT):%d %b %Y, %H:%M} NPT · "
                   "[Open-Meteo](https://open-meteo.com/) / GloFAS daily grid estimates · "
                   "River alignment unverified · No gauge readings or warnings")
    total = len(national.site_index())
    with st.container(key="live_metrics"):
        a, b, c, d = st.columns(4)
    a.metric("River groups", len(RIVERS), border=True)
    b.metric("Sites", total, border=True)
    c.metric("Demo sites" if net.fictional else "Reporting", len(net.flow), border=True)
    d.metric("Unavailable", total-len(net.flow), border=True)
    chart, panel = st.columns([2, 1])
    with panel.container(border=True):
        name = st.selectbox("River", list(RIVERS), key="river_choice")
        river = RIVERS[name]
        site = river.primary
        if len(river.sites) > 1:
            site = st.selectbox("Monitoring site", list(river.sites), index=1)
        else:
            st.subheader(site)
        q = net.flow.get(site)
        if q:
            st.metric("Today · m³/s", f"{q[-2]:,.2f}")
            st.metric("Tomorrow · m³/s", f"{q[-1]:,.2f}", f"{q[-1]-q[-2]:+.2f}", delta_color="off")
        else:
            st.info("Site data unavailable")
        lat, lon, _, path = river.sites[site]
        st.caption(f"[DHM location](https://dhm.gov.np/hydrology/{path}) · {lat:.4f}° N, {lon:.4f}° E")
        if site in net.grid:
            x, y = net.grid[site]
            st.caption(f"Model grid · {x:.4f}° N, {y:.4f}° E")
    with chart.container(border=True):
        st.subheader("Nepal · River network")
        st.plotly_chart(figure(net, name, st.context.theme.type == "dark"), key="national_map",
                        on_select=select_river, selection_mode="points", theme=None)
        st.caption("Select a river at its primary site · Gray indicates unavailable data · "
                   "[Natural Earth](https://www.naturalearthdata.com/) outline")
    compare(net, site, name)


def comparison(net, sites, relative):
    fig = go.Figure()
    for site in sites:
        q = net.flow[site]
        if relative and not q[0]:
            continue
        values = [100*(v/q[0]-1) for v in q] if relative else q
        fig.add_scatter(x=net.days, y=values, name=site, mode="lines+markers",
                        hovertemplate="%{y:,.2f}<extra>%{fullData.name}</extra>")
    fig.add_vrect(x0=net.days[-2], x1=net.days[-1], fillcolor="#16a99c",
                  opacity=.10, line_width=0)
    fig.update_layout(height=340, margin=dict(l=8, r=12, t=12, b=8),
                      hovermode="x unified", legend_orientation="h",
                      yaxis_title="Change from first day (%)" if relative else "Discharge (m³/s)")
    return fig


def compare(net, site, name):
    import pandas as pd

    st.subheader(f"{name} · {site} and other sites")
    st.caption("Seven completed days and a shaded outlook for today and tomorrow · UTC")
    options = list(net.flow)
    default = [s for s in [site] + [r.primary for r in RIVERS.values()]
               if s in options]
    chosen = st.multiselect("Compare sites", options, default=list(dict.fromkeys(default)),
                            key=f"compare_{site}")
    relative = st.radio("Scale", ["Discharge", "Change since first day"], horizontal=True,
                        label_visibility="collapsed") != "Discharge"
    skipped = [s for s in chosen if relative and not net.flow[s][0]]
    if skipped:
        st.caption("Zero starting flow prevents percentage comparison for " + ", ".join(skipped))
    if len(chosen) > len(skipped):
        st.plotly_chart(comparison(net, chosen, relative))
    else:
        st.info("Select a site with data or change the scale.")
    st.caption("Flow magnitude varies by river size. A larger value does not imply greater flood risk.")
    st.subheader("All monitoring sites")
    rows = []
    for s, r in national.site_index().items():
        q = net.flow.get(s)
        trend = ("Unavailable" if not q else "Rising" if q[-1] > q[-2]
                 else "Falling" if q[-1] < q[-2] else "Steady")
        rows.append({"River": r, "Site": s, "Outlook": trend,
                     "Yesterday (m³/s)": q[-3] if q else None,
                     "Today (m³/s)": q[-2] if q else None,
                     "Tomorrow (m³/s)": q[-1] if q else None})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption("Overview, River map, Forecast and History cover Tamakoshi. "
               "Local AI is limited to Singati. Simulator and Alerts use fictional scenarios.")
    if chosen:
        data = pd.DataFrame({"Date (UTC)": net.days, "Source": "Fictional demo" if net.fictional
                             else "Open-Meteo / GloFAS",
                             **{f"{s} (m³/s)": net.flow[s] for s in chosen}})
        st.download_button("Export selected flows", data.to_csv(index=False).encode("utf-8-sig"),
                           f"nepal-{'demo' if net.fictional else 'modeled'}-{net.days[-2]}.csv",
                           "text/csv")
