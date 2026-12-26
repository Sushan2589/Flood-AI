import unittest

from streamlit.testing.v1 import AppTest

import demo


def open_page(slug):
    return AppTest.from_file("app.py", default_timeout=60).run().switch_page(
        f"pages/{slug}.py"
    ).run()


class FeatureTests(unittest.TestCase):
    def test_outlook(self):
        app = open_page("forecast")
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "+55 m³/s")
        self.assertEqual(len(app.warning), 1)
        self.assertEqual(demo.level(449, 34), "Normal")
        self.assertEqual(demo.level(450), "Watch")
        self.assertEqual(demo.level(420, 60), "Alert")
        self.assertEqual(demo.level(500), "Alert")

    def test_history_filters(self):
        app = open_page("history")
        app.selectbox[0].select("Gongar")
        app.radio[0].set_value(24).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.dataframe[0].value), 4)
        self.assertEqual(app.metric[0].value, "280 m³/s")
        self.assertEqual(app.metric[2].value, f"{demo.RAIN} mm")
        for name, flow, *_ in demo.STATIONS:
            self.assertEqual(demo.history(name, 144)[-1][1], flow)

    def test_scenarios(self):
        app = open_page("simulator")
        app.selectbox[0].select("Below watch").run()
        self.assertIn("Normal", app.subheader[-1].value)
        app.slider[0].set_value(60).run()
        self.assertIn("Alert", app.subheader[-1].value)
        app.button[-1].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.slider[0].value, 18)
        self.assertEqual(demo.PROBABILITY, 42)

    def test_alert_review_and_preview(self):
        app = open_page("alerts")
        app.button[-1].click().run()
        self.assertEqual(len(app.success), 1)
        app.radio[0].set_value("Rainfall").run()
        self.assertEqual(sum("Rainfall increased" in m.value for m in app.markdown), 1)
        app.radio[1].set_value("SMS").run()
        self.assertIn("[DEMO]", app.code[0].value)
        app.selectbox[0].select("Alert").run()
        self.assertFalse(app.exception)
        self.assertFalse(app.code)
        self.assertEqual(len(app.success), 1)
