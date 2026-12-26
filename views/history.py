import csv
from io import StringIO

import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from demo import HISTORY, history
from ui import header

header("History", "Station archive")
left, right = st.columns(2)
site = left.selectbox("Station", list(HISTORY))
hours = right.radio("Period", [24, 72, 144], format_func=lambda h: f"{h//24} days" if h > 24 else "24 hours",
                    horizontal=True, index=2)
rows = history(site, hours)
times, flows, rain = zip(*rows)
a, b, c = st.columns(3)
a.metric("Peak discharge", f"{max(flows)} m³/s", border=True)
b.metric("Mean discharge", f"{sum(flows)/len(flows):.1f} m³/s", border=True)
c.metric("Basin rainfall", f"{sum(rain)} mm", border=True)

with st.container(border=True):
    st.subheader(f"{site} · Flow and basin rainfall")
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[.68, .32],
                        vertical_spacing=.08)
    fig.add_trace(go.Scatter(x=times, y=flows, mode="lines+markers", name="Flow",
                             line_color="#397ff1"), row=1, col=1)
    fig.add_trace(go.Bar(x=times, y=rain, name="Rain", marker_color="#109e96"), row=2, col=1)
    fig.update_yaxes(title="m³/s", row=1, col=1)
    fig.update_yaxes(title="mm", row=2, col=1)
    fig.update_layout(height=400, showlegend=False, hovermode="x unified",
                      margin=dict(l=10, r=15, t=15, b=10))
    st.plotly_chart(fig, config={"displaylogo": False})
    st.caption("Each timestamp ends a six-hour rainfall interval. All stations share the same demo rainfall.")

columns = ["Time (NPT)", "Flow (m³/s)", "Basin rain (mm/6h)"]
output = StringIO()
writer = csv.writer(output)
writer.writerow(["Demo station", *columns])
writer.writerows((site, *row) for row in rows)
st.download_button("Download filtered CSV", output.getvalue().encode("utf-8-sig"),
                   f"demo-{site}-{hours}h.csv", "text/csv")
st.dataframe(dict(zip(columns, zip(*reversed(rows)))), hide_index=True)
