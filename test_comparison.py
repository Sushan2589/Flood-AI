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
