"""Explicit opt-in for the experimental model, separate from the main outlook."""
import logging
from datetime import timedelta
from threading import Lock

import streamlit as st

from services import ensemble, model_inputs


@st.cache_resource(show_spinner=False)
def _resource():
    return Lock(), ensemble.load()


def run(today):
    lock, bundle = _resource()
    rows = model_inputs.history(today)
    with lock:
        result = ensemble.predict(bundle, [rows])[0]
    return rows[-1], result


def panel(snapshot):
    with st.container(border=True):
        st.subheader("Experimental ensemble · Singati")
        st.caption("Reference grid · 27.7314° N, 86.1628° E · Independent of the site chart above")
        st.warning("This model underperformed persistence in two retrospective comparisons. "
                   "It is for research only and cannot trigger warnings.")
        st.write("Uses the last completed UTC day to estimate the next calendar day. "
                 "This estimates today, not the next 24 hours from now.")
        if st.button("Run experimental model", icon=":material/science:"):
            st.session_state.pop("experiment", None)
            try:
                with st.spinner("Checking local model and four reference locations…"):
                    data, result = run(snapshot.today)
                st.session_state.experiment = (snapshot.fetched, data, result)
            except FileNotFoundError:
                st.info("Local model missing. See the optional model setup in README.md.")
            except ImportError:
                st.info("Install requirements-model.txt to use the local ensemble.")
            except Exception:
                logging.exception("Experimental forecast unavailable")
                st.error("Model or input validation failed. No experimental estimate was produced.")
        cached = st.session_state.get("experiment")
        if cached is None or cached[0] != snapshot.fetched:
            return
        _, data, result = cached
        st.write(f"**Input {data.day} → target {data.day + timedelta(days=1)} UTC**")
        a, b, c = st.columns(3)
        a.metric("Previous day · m³/s", f"{data.main:.3f}")
        b.metric("Ensemble · m³/s", f"{result.flow:.3f}")
        c.metric("Classifier score", f"{result.score:.2%}")
        st.caption(f"Reference threshold {result.threshold:.2f} m³/s. "
                   "The score is uncalibrated and is not a verified flood probability.")
        if result.lower <= result.flow <= result.upper:
            st.write(f"Model range · {result.lower:.3f}–{result.upper:.3f} m³/s")
        else:
            st.info("Inconsistent model bounds. Range withheld.")
        with st.expander("Inspect inputs and member estimates"):
            st.write("Reference grid inputs · m³/s")
            st.dataframe({"Point": ["Tsho Rolpa", "Gongar", "Singati", "Lower Tamakoshi"],
                          "Flow": [data.glacier, data.upper, data.main, data.lower]},
                         hide_index=True)
            st.dataframe({"Member": list(result.members),
                          "Estimate (m³/s)": list(result.members.values())}, hide_index=True)
            st.caption("Different river cells can have very different discharge. "
                       "The reference feature recipe approximates long windows and glacial weather.")
