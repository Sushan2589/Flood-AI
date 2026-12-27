"""Streamlit Community Cloud entry point. Keep the research API on the same origin."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ.setdefault("FLOODAI_MODEL_DIR", str(Path.home() / ".cache" / "flood-ai"))

import streamlit as st
from starlette.applications import Starlette
from starlette.responses import RedirectResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

import api


async def asset(request):
    # Community Cloud doesn't run npm. Pages hosts the same locked public assets.
    name = request.path_params["name"]
    allowed = {"three.core.min.js", "three.module.min.js", "three.txt", "fraunces.txt",
               "dm-sans.txt", "dm-sans-normal.woff2", "fraunces-normal.woff2", "fraunces-italic.woff2"}
    if name not in allowed:
        return Response(status_code=404)
    return RedirectResponse("https://sushan2589.github.io/Flood-AI/lib/" + name)


def main():
    st.set_page_config(page_title="Flood AI | Rivers of Nepal", layout="wide")
    # Community Cloud waits for a Streamlit session before revealing the app.
    # Resolve against the inner document so the hosting proxy prefix survives.
    st.html("""<style>
        [data-testid="stHeader"] {display:none}
        [data-testid="stMainBlockContainer"] {padding:0; max-width:none}
        iframe[title="Flood AI river journal"] {
            position:fixed; inset:0; width:100%; height:100dvh; border:0;
        }
    </style>""")
    st.iframe(
        '<meta http-equiv="refresh" content="0; url=./journal/">'
        '<a href="./journal/">Open Flood AI</a>',
        height="stretch", alt="Flood AI river journal",
    )


journal = Starlette(routes=[
    Route("/lib/{name}", asset),
    Mount("/", app=StaticFiles(directory=ROOT / "site", html=True)),
])
app = st.App(main, routes=[
    Mount("/journal", app=journal),
    Route("/api/{path:path}", api.app, methods=["GET"]),
    Route("/docs", api.app),
    Route("/openapi.json", api.app),
])
