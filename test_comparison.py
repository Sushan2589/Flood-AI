import unittest

import pandas as pd

from services.comparison import ROOT, detection, performance, read_holdout


class ComparisonTests(unittest.TestCase):
    def test_threshold_boundaries(self):
        data = pd.DataFrame(dict(actual=[6.69, 1, 9], Persistence=[5, 1, 7],
                                 Reference=[6.69, 0, 1], score_Reference=[0, .6, 0],
                                 ExtraTrees=[3, 2, 7], score_LightGBM=[.6, 0, 0]))
        table = detection(data)
        self.assertEqual(table.loc["Reference"].tolist(), [1, 1, 1])
        self.assertEqual(table.loc["ExtraTrees + LightGBM"].tolist(), [2, 0, 0])

    @unittest.skipUnless((ROOT/"holdout.csv").exists(), "Local holdout unavailable")
    def test_published_holdout(self):
        data = read_holdout(ROOT/"holdout.csv")
        table = performance(data)
        self.assertAlmostEqual(table.loc["ExtraTrees", "MAE"], .144064, places=5)
        self.assertEqual(detection(data).loc["Reference"].tolist(), [19, 9, 16])
        self.assertTrue(performance(data.head(1))["High-flow MAE"].isna().all())

    @unittest.skipUnless((ROOT/"holdout.csv").exists(), "Local holdout unavailable")
    def test_filters(self):
        from streamlit.testing.v1 import AppTest
        app = AppTest.from_file("views/intelligence.py", default_timeout=45).run()
        self.assertFalse(app.exception)
        app.selectbox[0].select("2024")
        app.selectbox[1].select("LightGBM").run()
        self.assertEqual(app.metric[0].value, "0.155")
        app.radio[0].set_value("High-flow detection").run()
        self.assertFalse(app.exception)
        self.assertIn("366", app.subheader[0].value)

    def test_untrusted_bundle(self):
        from unittest.mock import patch
        from services import candidates
        with patch.object(candidates, "FILE") as file:
            file.read_bytes.return_value = b"invalid"
            with self.assertRaises(ValueError):
                candidates.load()

    @unittest.skipUnless((ROOT/"candidates.joblib").exists(), "Candidates unavailable")
    def test_saved_estimators(self):
        from services.candidates import load, importance, estimates
        from download_history import archive
        bundle = load()
        for task, name in [("flow", "ExtraTrees"), ("flow", "LightGBM"), ("event", "LightGBM")]:
            self.assertAlmostEqual(importance(bundle, task, name).sum(), 100)
        flows, score = estimates(bundle, archive()[-8:-1])
        last = read_holdout(ROOT/"holdout.csv").iloc[-1]
        for name, value in flows.items():
            self.assertAlmostEqual(value, last[name])
        self.assertAlmostEqual(score, last.score_LightGBM)

    def test_summary_without_local_results(self):
        from unittest.mock import patch
        from streamlit.testing.v1 import AppTest
        with patch("intelligence_views.cached_results", side_effect=FileNotFoundError):
            app = AppTest.from_file("views/intelligence.py", default_timeout=45).run()
            self.assertFalse(app.exception)
            self.assertIn("unavailable", app.warning[0].value)
