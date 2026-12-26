import os
from unittest import TestCase, mock

from fastapi.testclient import TestClient

import api
from test_hydro import sample


class Routes(TestCase):
    def setUp(self):
        api.cache.clear()
        self.client = TestClient(api.app)

    def test_contract(self):
        self.assertEqual(self.client.get("/api/basins").json(), list(api.bundles.PINS))
        self.assertFalse(self.client.get("/api/health").json()["delivery"])
        self.assertEqual(self.client.get("/api/unknown").status_code, 404)
        self.assertEqual(self.client.get("/api/koshi/send").status_code, 422)
        with mock.patch.object(api.bundles, "load", side_effect=ValueError):
            self.assertEqual(self.client.get("/api/koshi").status_code, 503)
        with mock.patch.object(api, "model"), mock.patch.object(api.hydro, "collect", side_effect=TimeoutError):
            self.assertEqual(self.client.get("/api/koshi").status_code, 502)

    def test_local(self):
        if not os.getenv("FLOODAI_MODEL_DIR"):
            self.skipTest("Private integration test")
        for k in api.bundles.PINS:
            url = "/api/"+k
            self.assertTrue(self.client.get(url+"/health").json()["loaded"])
            with mock.patch.object(api.hydro, "collect", side_effect=lambda b, day: sample(b)) as get:
                result = self.client.get(url).json()
                forecast = result["forecast"]
                combined = forecast["intercept"] + sum(
                    forecast["weights"][k]*v for k, v in forecast["members"].items())
                self.assertAlmostEqual(combined, forecast["discharge"], places=3)
                self.assertFalse(result["warnings"]["delivery"])
                self.assertIsNone(result["risk"]["probability"])
                for section in api.Section:
                    item = self.client.get(url+"/"+section.value).json()
                    self.assertEqual(item[section.value], result[section.value])
                get.assert_called_once()
