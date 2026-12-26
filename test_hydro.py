import os
import unittest

import numpy as np
import pandas as pd

from services import bundles, hydro, stack


def sample(b):
    raw = {s: np.arange(45.)+20 for s in hydro.locations(b["basin_config"])}
    for zone in ["valley", "glacier"]:
        for key in hydro.FIELDS:
            raw[zone+"_"+key] = 1.
    raw["soil"] = .25
    return pd.DataFrame(raw, index=pd.date_range("2026-01-01", periods=45))


class Engineering(unittest.TestCase):
    def test_window(self):
        b = {"basin_config": {"snapped_points": [{"name": "main"}, {"name": "high"}]},
             "thresholds": {"soil_min_train": .1, "soil_max_train": .5},
             "feature_cols": ["q_target_vel", "q_target_acc", "q_target_mean_30d",
                              "q_high_lag2", "soil_sat_pct"]}
        raw = sample(b)
        x = hydro.engineer(b, raw)
        np.testing.assert_allclose(x.iloc[0], [1, 0, 34.5, 47, 37.5])
        raw.iloc[-1, 0] = 9999
        pd.testing.assert_frame_equal(x.iloc[:-1], hydro.engineer(b, raw).iloc[:-1])
        with self.assertRaises(ValueError):
            hydro.engineer(b, raw.drop(raw.index[3]))
        raw.iloc[0, 0] = np.nan
        with self.assertRaises(ValueError):
            hydro.engineer(b, raw)

    @unittest.skipUnless(os.getenv("FLOODAI_MODEL_DIR"), "Private bundles required")
    def test_forward(self):
        for key in bundles.PINS:
            with self.subTest(basin=key):
                b = bundles.load(key)
                x = hydro.engineer(b, sample(b))
                with self.assertRaises(ValueError):
                    stack.predict(b, x.iloc[:, ::-1])
                q, low, high, members = stack.predict(b, x)
                np.testing.assert_allclose(q, stack.predict(b, x)[0])
                self.assertEqual(set(members), set(b["model_order"]))
                self.assertEqual((b["q10_model"].quantile, b["q90_model"].quantile), (.1, .9))
