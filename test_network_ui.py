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

    def test_comparison(self):
        app = demo_app().switch_page("views/national.py").run()
        self.assertEqual(len(app.get("plotly_chart")), 2)
        self.assertEqual(len(app.dataframe[0].value), 8)
        app.radio[0].set_value("Change since first day").run()
        self.assertFalse(app.exception)
        app.multiselect[0].set_value([]).run()
        self.assertEqual(len(app.get("plotly_chart")), 1)

    def test_zero_base(self):
        from national_view import comparison
        net = demo()
        net.flow["Chatara"] = (0,) * 9
        fig = comparison(net, ["Chatara", "Kusum"], True)
        self.assertEqual(len(fig.data), 1)
        self.assertEqual(fig.data[0].y[0], 0)

    def test_partial_network(self):
        from unittest.mock import patch
        net = demo()
        net.fictional = False
        del net.flow["Singati"]
        app = demo_app().switch_page("views/national.py").run()
        with patch("services.national.load", return_value=net):
            app.toggle[0].set_value(False).run()
        self.assertFalse(app.exception)
        self.assertIn("Unavailable", app.dataframe[0].value["Outlook"].values)
