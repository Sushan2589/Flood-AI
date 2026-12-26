import unittest

from national_view import figure
from services.basins import RIVERS
from services.national import demo
from test_support import demo_app


class MapTests(unittest.TestCase):
    def test_markers(self):
        fig = figure(demo(), "Bagmati")
        self.assertEqual([t.customdata[0] for t in fig.data[1:]], list(RIVERS))
        self.assertGreater(len(fig.data[0].x), 50)

    def test_navigation(self):
        app = demo_app().switch_page("views/national.py").run()
        self.assertFalse(app.exception)
        app.selectbox[0].select("Karnali").run()
        self.assertFalse(app.exception)
        self.assertIn("2,810.00", [m.value for m in app.metric])
