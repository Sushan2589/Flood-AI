import unittest
from datetime import date, timedelta

from services.model_inputs import FLOOD, POINTS, SOIL, WEATHER_UNITS, history


class InputTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 7, 10)
        dates = [str(self.today-timedelta(days=n)) for n in range(7, -1, -1)]
        self.rivers = [
            dict(latitude=lat, longitude=lon, location_id=i, utc_offset_seconds=0,
                 daily_units={"river_discharge": "m³/s"},
                 daily=dict(time=dates, river_discharge=[i/10]*7 + [999]))
            for i, (lat, lon) in enumerate(POINTS.values())
        ]
        self.weather = dict(utc_offset_seconds=0, daily_units=WEATHER_UNITS,
                            daily={"time": dates, **{k: [0]*8 for k in WEATHER_UNITS}},
                            hourly_units={SOIL: "m³/m³"},
                            hourly={"time": [d+"T23:00" for d in dates], SOIL: [.24]*7 + [.92]})

    def get(self, url, params):
        if url == FLOOD:
            self.assertEqual(params["latitude"], "27.8617,27.8442,27.7314,27.525")
            self.assertEqual(params["longitude"], "86.4769,86.2205,86.1628,86.075")
            return self.rivers
        self.assertEqual(params["latitude"], 27.7314)
        return self.weather

    def test_cutoff_and_scale(self):
        row = history(self.today, get=self.get)[-1]
        self.assertEqual(row.day, self.today-timedelta(days=1))
        self.assertEqual((row.glacier, row.upper, row.main, row.lower), (0, .1, .2, .3))
        self.assertEqual(row.moisture, .24)

    def test_bad_sources(self):
        self.weather["hourly"][SOIL][-2] = None
        with self.assertRaises(ValueError):
            history(self.today, get=self.get)
        self.rivers.pop()
        with self.assertRaises(ValueError):
            history(self.today, get=self.get)

    def test_features(self):
        from services.features import features
        rows = history(self.today, get=self.get)
        result = features(rows)
        self.assertEqual(len(result), 58)
        self.assertEqual(result["q_main"], .2)
        self.assertEqual(result["soil_mid"], .24)
        self.assertEqual(result["basin_precip"], 0)
        with self.assertRaises(ValueError):
            features(rows[1:])

    def test_digest_precedes_deserialization(self):
        from unittest.mock import patch
        from services import ensemble
        with patch.object(ensemble, "artifact") as path:
            path.return_value.read_bytes.return_value = b"unknown"
            with self.assertRaisesRegex(ValueError, "digest"):
                ensemble.load()

    def test_feature_order_and_reconstruction(self):
        import numpy as np
        from unittest.mock import Mock
        from services.ensemble import predict
        from services.features import features
        rows = history(self.today, get=self.get)
        columns = list(reversed(features(rows)))
        model = Mock()
        model.predict.return_value = [.1]
        model.classes_ = [0, 1]
        model.predict_proba.return_value = np.array([[.7, .3]])
        names = list("abcdef")
        bundle = dict(features=columns, model_names=names, base_models=dict.fromkeys(names, model),
                      meta_learner=model, q_low_model=model, q_high_model=model,
                      threshold=6.69, flood_clf=model)
        result = predict(bundle, [rows])[0]
        self.assertAlmostEqual(result.flow, .3)
        self.assertEqual(list(model.predict.call_args_list[0].args[0]), columns)
        self.assertEqual(result.score, .3)
        model.predict.return_value = [np.nan]
        with self.assertRaises(ValueError):
            predict(bundle, [rows])

    def test_replay_excludes_target(self):
        from dataclasses import replace
        from unittest.mock import patch
        from services.ensemble import Prediction
        from validate_model import evaluate
        rows = history(self.today, get=self.get)
        target = replace(rows[-1], day=self.today, main=.5)
        with patch("validate_model.predict", return_value=[
            Prediction(.4, .1, .6, .01, 6.69, {})
        ]) as predictor:
            metrics = evaluate(rows+[target], {})
            self.assertEqual(predictor.call_args.args[1], [rows])
            self.assertAlmostEqual(metrics["model_mae_m3s"], .1)
            self.assertAlmostEqual(metrics["persistence_mae_m3s"], .3)


class PanelTests(unittest.TestCase):
    def test_explicit_run_and_failed_retry(self):
        from unittest.mock import patch
        from streamlit.testing.v1 import AppTest
        from services.ensemble import Prediction
        from services.model_inputs import Day
        data = Day(date(2026, 5, 1), .2, 1., .5, 4., 0, 0, 15, 10, 0, 16, .24)
        result = Prediction(.6, .7, .8, .1, 6.69, {"example": .6})
        with patch("model_panel.run", side_effect=[(data, result), ValueError("bad input")]) as run:
            app = AppTest.from_string("""
from model_panel import panel
from types import SimpleNamespace
from datetime import date
panel(SimpleNamespace(fetched=1, today=date(2026, 5, 2)))
""", default_timeout=60).run()
            run.assert_not_called()
            app.button[0].click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.metric[1].value, "0.600")
            self.assertIn("withheld", app.info[0].value)
            with self.assertLogs(level="ERROR"):
                app.button[0].click().run()
            self.assertFalse(app.metric)
            self.assertEqual(len(app.error), 1)


class LocalBundleTests(unittest.TestCase):
    def test_reference_regression(self):
        from importlib.util import find_spec
        from services.ensemble import artifact, load, predict
        from services.model_inputs import Day

        try:
            artifact()
        except FileNotFoundError:
            self.skipTest("Local bundle not installed")
        for package in ("joblib", "sklearn", "xgboost", "catboost", "lightgbm"):
            if find_spec(package) is None:
                self.skipTest("Optional model dependencies not installed")
        # Synthetic dry window for regression testing, not a field observation.
        rows = [Day(date(2026, 11, 10)+timedelta(days=i), .13, .58, .89 if i < 6 else .86,
                    1.38, 0., 0, 18., 6., 0., 16., .25) for i in range(7)]
        result = predict(load(), [rows])[0]
        self.assertEqual(len(result.members), 6)
        self.assertAlmostEqual(result.threshold, 6.69)
        self.assertAlmostEqual(result.flow, .861574, places=4)
        self.assertAlmostEqual(result.lower, .795333, places=4)
        self.assertAlmostEqual(result.upper, .864652, places=4)
        self.assertLess(result.score, .001)
