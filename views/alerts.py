import streamlit as st

from demo import EVENTS, FORECAST, NOW, PROBABILITY, WATCH, level
from ui import header, station_table

header("Alerts")
status = level(FORECAST, PROBABILITY)
event_id = (NOW, status, FORECAST, PROBABILITY)
reviewed = st.session_state.get("reviewed") == event_id
st.caption("Session only · Automatic delivery disabled · No background monitoring")
active, history, settings = st.tabs(["Current status", "Event history", "Notification preview"])

with active:
    with st.container(border=True):
        st.subheader(f"Singati · {status}")
        st.write(f"Forecast **{FORECAST} m³/s** · Watch threshold **{WATCH} m³/s** · "
                 f"Flood probability **{PROBABILITY}%**")
        if reviewed:
            st.success("Reviewed in this session. The risk level is unchanged.")
        elif status != "Normal":
            if st.button("Mark reviewed", type="primary"):
                st.session_state.reviewed = event_id
                st.rerun()
    station_table()

with history:
    st.subheader(f"{NOW:%d %B %Y} · NPT")
    category = st.radio("Event type", ["All", "Watch", "Rainfall"], horizontal=True)
    filtered = [(time, message) for time, _, message in EVENTS
                if category == "All" or message.startswith(category)]
    for time, message in filtered:
        with st.container(border=True):
            st.write(f"**{time}** · {message}")
    if not filtered:
        st.info("No matching events.")

with settings:
    st.subheader("Test a notification rule")
    st.caption("Preview only. No addresses, credentials or external delivery.")
    minimum = st.selectbox("Minimum severity", ["Watch", "Alert"])
    channel = st.radio("Format", ["Email", "SMS"], horizontal=True)
    if status == "Alert" or status == minimum:
        subject = f"[DEMO] Singati · {status}"
        body = f"{NOW:%d %b %H:%M} NPT · 24h flow {FORECAST} m³/s · Probability {PROBABILITY}%"
        st.code(f"Subject: {subject}\n\n{body}" if channel == "Email" else f"{subject} · {body}",
                language=None, wrap_lines=True)
    else:
        st.info("Current status is below the selected severity. No preview generated.")
