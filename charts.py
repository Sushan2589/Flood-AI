"""Illustrative data for the July 18 demo. No telemetry or inference."""
from datetime import timedelta
from pathlib import Path

import plotly.graph_objects as go
from base64 import b64encode
from functools import lru_cache

from demo import DANGER, DATES, FLOWS, FORECAST, HIGH, LOW, NOW, STATIONS, TOMORROW, WATCH

BLUE = "#155ef5"
TEAL = "#009e98"


def hydrograph():
    fig = go.Figure()
    fig.add_scatter(x=DATES, y=FLOWS, mode="lines", name="Observed",
                    line=dict(color=BLUE, width=3), hovertemplate="%{y} m³/s")
    fig.add_scatter(x=[NOW], y=[FLOWS[-1]], mode="markers", showlegend=False,
                    marker=dict(color=BLUE, size=12), hoverinfo="skip")
    fig.add_scatter(x=[TOMORROW], y=[FORECAST], name="24h forecast", mode="markers",
                    marker=dict(color=TEAL, symbol="diamond", size=13),
                    error_y=dict(type="data", array=[HIGH - FORECAST], arrayminus=[FORECAST - LOW],
                                 symmetric=False, width=8, color=TEAL),
                    hovertemplate=f"{FORECAST} m³/s · Range {LOW}–{HIGH}<extra></extra>")
    for level, name, color in [(WATCH, "Watch", "#ad5b00"), (DANGER, "Danger", "#dc2626")]:
        fig.add_hline(y=level, line_dash="dash", line_color=color, line_width=1.4,
                      annotation_text=f"{name} {level}", annotation_position="top left",
                      annotation_font_color=color)
    fig.add_vline(x=NOW, line_dash="dot", line_width=1, line_color="#162440")
    fig.update_xaxes(tickvals=DATES[::8]+[TOMORROW],
                     ticktext=["Jul 12", "Jul 14", "Jul 16", "Now", "+24h"],
                     range=[DATES[0], TOMORROW+timedelta(hours=10)])
    fig.update_yaxes(range=[200, 550], dtick=50, title="m³/s")
    fig.update_layout(height=300, margin=dict(l=5, r=16, t=14, b=0),
                      template="plotly_white", font=dict(size=13, color="#253653"),
                      legend=dict(orientation="h", x=.5, xanchor="center", y=-.15))
    return fig


@lru_cache(maxsize=1)
def terrain_uri():
    asset = Path(__file__).parent / "assets/terrain.webp"
    return "data:image/webp;base64," + b64encode(asset.read_bytes()).decode("ascii")


def basin(rows=STATIONS):
    fig = go.Figure()
    fig.add_layout_image(source=terrain_uri(), xref="x", yref="y", x=0, y=1024,
                         sizex=1536, sizey=1024, sizing="stretch", layer="below")
    for name, flow, _, status, x, y in rows:
        watch = status == "Watch"
        fig.add_scatter(x=[x], y=[1024-y], mode="markers", name=name,
                        marker=dict(size=16, color="#ffae12" if watch else "#102343",
                                    line=dict(width=3, color="white")),
                        hovertemplate=f"{flow} m³/s · {status}<extra>{name}</extra>")
        fig.add_annotation(x=x, y=1024-y, text=f"<b>{name}</b>", showarrow=False,
                           xanchor="left", xshift=13, borderpad=4,
                           bgcolor="#ffe09b" if watch else "white", font_color="#102343")
    fig.update_xaxes(range=[0, 1536], visible=False)
    fig.update_yaxes(range=[0, 1024], visible=False)
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=0, b=0),
                      showlegend=False, dragmode="pan")
    return fig


def station_map(selected, dark=False, labels=True, rows=STATIONS):
    """Offline longitude/latitude plot, scaled for the basin's central latitude."""
    from math import cos, radians
    from services.basins import SITES

    ink = "#edf4ff" if dark else "#193454"
    grid = "rgba(127,150,177,.25)"
    fig = go.Figure()
    for name, flow, _, status, *_ in rows:
        lat, lon, *_ = SITES[name]
        focus = name == selected
        fig.add_scatter(
            x=[lon], y=[lat], name=name, customdata=[name],
            mode="markers+text" if labels else "markers",
            text=[name], textposition="top center",
            marker=dict(size=22 if focus else 15,
                        color="#f9aa22" if status == "Watch" else "#0aa794",
                        line=dict(width=3 if focus else 1, color=ink)),
            hovertemplate=f"{name} · {status}<br>{flow} m³/s<extra></extra>",
        )
    fig.update_layout(
        height=460, margin=dict(l=72, t=18, b=62, r=24), font_color=ink,
        showlegend=False, dragmode="pan", uirevision="sites",
        plot_bgcolor="rgba(65,155,208,.08)", paper_bgcolor="rgba(0,0,0,0)",
    )
    fig.update_xaxes(title="Longitude °E", range=[86.035, 86.275], gridcolor=grid,
                     tickformat=".2f", nticks=5)
    fig.update_yaxes(title="Latitude °N", range=[27.59, 27.88], gridcolor=grid,
                     scaleanchor="x", scaleratio=1/cos(radians(27.75)), tickformat=".2f")
    return fig
