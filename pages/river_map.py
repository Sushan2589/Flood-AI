import streamlit as st
from ui import header, station_table
from charts import basin

header("River map")
st.caption("Illustrated terrain · Locations are illustrative")
st.plotly_chart(basin().update_layout(height=480), theme=None)
station_table()
