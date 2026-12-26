import unittest
from unittest.mock import patch

from services import national
from services.basins import RIVERS, site_index


class NetworkTests(unittest.TestCase):
    def setUp(self):
        self.demo = national.demo()
        self.rows = [
            dict(location_id=i, latitude=national.GRID.get(s, RIVERS[r].sites[s])[0], longitude=national.GRID.get(s, RIVERS[r].sites[s])[1],
                 utc_offset_seconds=0, daily_units={"river_discharge": "m³/s"},
                 daily=dict(time=[d.isoformat() for d in self.demo.days],
                            river_discharge=list(self.demo.flow[s])))
            for i, (s, r) in enumerate(site_index().items())
        ]

    def fetch(self):
        return national.fetch(lambda url, params: self.rows, self.demo.fetched)

    def test_all_sites(self):
        self.assertEqual((len(RIVERS), len(self.rows)), (6, 8))
        self.assertEqual(self.fetch().flow, self.demo.flow)
        self.assertFalse(self.fetch().fictional)

    def test_partial(self):
        self.rows[-1]["daily"]["river_discharge"][1] = None
        self.rows[0]["latitude"] = 0
        result = self.fetch()
        self.assertEqual(len(result.flow), 6)
        self.assertNotIn("Kusum", result.flow)
        self.assertFalse(result.fictional)

    def test_wrong_order(self):
        self.rows.reverse()
        with self.assertRaises(ValueError):
            self.fetch()

    def test_offline(self):
        with patch.object(national, "fetch", side_effect=TimeoutError):
            self.assertEqual(national.load(), self.demo)
