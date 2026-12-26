import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from services import telemetry as api


class TelemetryTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 7, 18, 9, tzinfo=timezone.utc)
        self.days = [(self.now.date()+timedelta(days=i)).isoformat() for i in range(-7, 2)]
        self.rivers = [
            dict(location_id=i, utc_offset_seconds=0, daily_units={"river_discharge": "m³/s"},
                 daily=dict(time=self.days, river_discharge=list(range(9))))
            for i in range(3)
        ]
        self.weather = dict(utc_offset_seconds=0, daily_units=dict(
            precipitation_sum="mm", temperature_2m_max="°C", temperature_2m_min="°C"),
            daily=dict(time=self.days[:-1], precipitation_sum=[0]*8,
                       temperature_2m_max=[8]*8, temperature_2m_min=[-2]*8))

    def snapshot(self):
        return api.fetch(lambda url, params: self.rivers if url == api.FLOOD else self.weather,
                         self.now)

    def test_dates_and_zero(self):
        self.rivers[0]["daily"]["time"] = self.days[::-1]
        snap = self.snapshot()
        self.assertEqual(snap.flow["Gongar"][-1], 0)
        self.assertEqual(snap.rain, (0,)*7)
        self.assertEqual(snap.low, -2)
        self.assertIsNone(snap.soil)

    def test_invalid(self):
        for value in [None, -1, float("nan"), "bad"]:
            self.rivers[1]["daily"]["river_discharge"][0] = value
            with self.assertRaises(ValueError):
                self.snapshot()

    def test_stale(self):
        self.weather["daily"]["time"] = ["2020-01-01"] + self.days[:7-1] + self.days[7:8]
        with self.assertRaises(KeyError):
            self.snapshot()

    def test_fallback(self):
        for problem in [TimeoutError(), ValueError()]:
            with patch.object(api, "fetch", side_effect=problem):
                snapshot, reason = api.load()
                self.assertIsNone(snapshot)
                self.assertTrue(reason)

    def test_recovery_and_cache(self):
        with patch.object(api, "load", side_effect=[(None, "Offline."), (self.snapshot(), None)]) as load:
            app = AppTest.from_string("""
import live
import streamlit as st
snapshot, reason = live.source()
if snapshot:
    live.outlook(snapshot)
else:
    st.warning(reason)
""", default_timeout=60).run()
            self.assertIn("Offline.", app.warning[0].value)
            next(b for b in app.button if b.label == "Refresh source").click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.metric[0].value, "7.00")
            app.run()
            self.assertFalse(app.exception)
            self.assertEqual(load.call_count, 2)
            self.assertFalse(app.warning)

    def test_actual_fallback_page(self):
        with patch.object(api, "load", return_value=(None, "Offline.")):
            app = AppTest.from_file("app.py", default_timeout=60).run()
            self.assertIn("Demo fallback", app.warning[0].value)
            self.assertEqual(len(app.get("plotly_chart")), 2)

    def test_live_map_and_archive(self):
        from live import daily_frame, map_rows
        from charts import station_map
        snap = self.snapshot()
        rows = map_rows(snap)
        fig = station_map("Singati", rows=rows)
        self.assertIn("7 m³/s", fig.data[1].hovertemplate)
        self.assertNotIn("Watch", fig.data[1].hovertemplate)
        frame = daily_frame(snap, "Gongar", 3)
        self.assertEqual(frame["Discharge (m³/s)"].tolist(), [4, 5, 6])
        self.assertEqual(frame.iloc[-1, 0], snap.today - timedelta(days=1))

    def test_live_views(self):
        with patch.object(api, "load", return_value=(self.snapshot(), None)):
            app = AppTest.from_string("""
import live
snapshot, _ = live.source()
live.history(snapshot)
live.river_map(snapshot)
""", default_timeout=60).run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.dataframe[0].value), 7)

    def test_cache_rolls_over_at_utc_midnight(self):
        app = AppTest.from_string("""
import live
live.source()
""", default_timeout=60)
        stamp = self.now.replace(hour=23, minute=59)
        with patch("live.datetime") as clock, patch.object(
            api, "load", return_value=(self.snapshot(), None)
        ) as load:
            clock.now.return_value = stamp
            app.run()
            clock.now.return_value = stamp + timedelta(minutes=1)
            app.run()
            self.assertFalse(app.exception)
            self.assertEqual(load.call_count, 2)
