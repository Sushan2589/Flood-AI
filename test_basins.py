import unittest

from services.basins import RIVERS, site_index


class RegistryTests(unittest.TestCase):
    def test_station_contract(self):
        self.assertEqual(len(site_index()), sum(len(r.sites) for r in RIVERS.values()))
        for river in RIVERS.values():
            self.assertIn(river.primary, river.sites)
            for lat, lon, _, path in river.sites.values():
                self.assertTrue(26 < lat < 31 and 80 < lon < 89)
                self.assertRegex(path, r"^(hms-Single|rainfallSingle)/[0-9]+$")

    def test_only_singati_has_local_inference(self):
        self.assertEqual([(k, v.model_site) for k, v in RIVERS.items() if v.model_site],
                         [("Tamakoshi", "Singati")])
