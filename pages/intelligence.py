import streamlit as st

from intelligence_views import historical

st.html('<div id="overview">Model Intelligence <span>Research</span></div>')
st.caption("Singati reference grid · Daily discharge in m³/s · UTC")
st.info("Targets are Open-Meteo modeled flows. No independent gauge validation or operational alerts.")
historical()
with st.expander("Data and limitations"):
    st.write("The original model’s training dates are unknown. Archived weather and flow can be "
             "revised after the forecast date. The Singati reference grid differs from the main dashboard grid.")
    st.write("ExtraTrees was selected by validation MAE and LightGBM by validation Brier score. "
             "Lower test errors from other models do not change that selection. A score is not a calibrated probability.")
    st.markdown("[Benchmark methods and results](https://github.com/Sushan2589/Flood-AI/blob/main/BENCHMARK.md)")
