import unittest

from streamlit.testing.v1 import AppTest

from charts import hydrograph
from demo import STATIONS


class OverviewTests(unittest.TestCase):
    def test_forecast_is_one_day_ahead(self):
        observed, _, forecast = hydrograph().data
        self.assertEqual(observed.y[-1], STATIONS[1][1])
        self.assertEqual(len(forecast.x), 1)
        self.assertEqual((forecast.x[0] - observed.x[-1]).total_seconds(), 86400)
        self.assertEqual(forecast.y[0] - forecast.error_y.arrayminus[0], 440)
        self.assertEqual(forecast.y[0] + forecast.error_y.array[0], 520)

    def test_overview_refresh(self):
        app = AppTest.from_file("app.py", default_timeout=60).run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.get("plotly_chart")), 2)
        app.button[0].click().run()
        self.assertFalse(app.exception)
        self.assertIn("Demo reloaded", app.toast[0].value)

    def test_pages(self):
        app = AppTest.from_file("app.py", default_timeout=60).run()
        for slug in ("river_map", "forecast", "history", "simulator", "alerts"):
            with self.subTest(page=slug):
                app.switch_page(f"pages/{slug}.py").run()
                self.assertFalse(app.exception)
