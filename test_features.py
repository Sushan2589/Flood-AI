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
