"""Illustrative data for the July 18 demo. No telemetry or inference."""
from datetime import datetime, timedelta
from pathlib import Path

import plotly.graph_objects as go
from PIL import Image

NOW = datetime(2026, 7, 18, 8)
BLUE = "#155ef5"
TEAL = "#009e98"
STATIONS = [
    ("Gongar", 280, "Rising", "Normal", 595, 182),
    ("Singati", 420, "Rising", "Watch", 643, 519),
    ("Busti", 465, "Steady", "Normal", 783, 828),
]


def hydrograph():
    values = [238, 245, 241, 249, 258, 262, 271, 269, 282, 290, 296, 311,
              304, 320, 333, 329, 351, 360, 369, 366, 375, 395, 402, 413, 420]
    dates = [NOW - timedelta(hours=6*i) for i in reversed(range(len(values)))]
    tomorrow = NOW + timedelta(days=1)
    fig = go.Figure()
    fig.add_scatter(x=dates, y=values, mode="lines", name="Observed",
                    line=dict(color=BLUE, width=3), hovertemplate="%{y} m³/s")
    fig.add_scatter(x=[NOW], y=[420], mode="markers", showlegend=False,
                    marker=dict(color=BLUE, size=12), hoverinfo="skip")
    fig.add_scatter(x=[tomorrow], y=[475], name="24h forecast", mode="markers",
                    marker=dict(color=TEAL, symbol="diamond", size=13),
                    error_y=dict(type="data", array=[45], arrayminus=[35],
                                 symmetric=False, width=8, color=TEAL),
                    hovertemplate="475 m³/s · Range 440–520<extra></extra>")
    for level, name, color in [(450, "Watch", "#ad5b00"), (500, "Danger", "#dc2626")]:
        fig.add_hline(y=level, line_dash="dash", line_color=color, line_width=1.4,
                      annotation_text=f"{name} {level}", annotation_position="top left",
                      annotation_font_color=color)
    fig.add_vline(x=NOW, line_dash="dot", line_width=1, line_color="#162440")
    fig.update_xaxes(tickvals=dates[::8]+[tomorrow],
                     ticktext=["Jul 12", "Jul 14", "Jul 16", "Now", "+24h"],
                     range=[dates[0], tomorrow+timedelta(hours=10)])
    fig.update_yaxes(range=[200, 550], dtick=50, title="m³/s")
    fig.update_layout(height=300, margin=dict(l=5, r=16, t=14, b=0),
                      template="plotly_white", font=dict(size=13, color="#253653"),
                      legend=dict(orientation="h", x=.5, xanchor="center", y=-.15))
    return fig


def basin():
    fig = go.Figure()
    with Image.open(Path(__file__).parent / "assets/terrain.png") as terrain:
        fig.add_layout_image(source=terrain, xref="x", yref="y", x=0, y=1024,
                             sizex=1536, sizey=1024, sizing="stretch", layer="below")
    for name, flow, _, status, x, y in STATIONS:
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
