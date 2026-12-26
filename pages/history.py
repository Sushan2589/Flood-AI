import streamlit as st
from ui import header
from demo import DATES, FLOWS

header("History")
st.dataframe({"Time (NPT)": DATES[::-1], "Discharge (m³/s)": FLOWS[::-1]}, hide_index=True)
