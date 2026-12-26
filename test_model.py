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
