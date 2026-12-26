from streamlit.testing.v1 import AppTest


def demo_app():
    app = AppTest.from_file("app.py", default_timeout=60)
    app.session_state["demo_mode"] = True
    return app.run()
