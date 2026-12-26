import streamlit as st
from ui import header, metrics, discharge, forecast
header("Forecast")
metrics()
discharge()
if st.button("View forecast details"):
    forecast()
