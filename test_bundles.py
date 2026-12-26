import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from services import bundles


class BundleTests(unittest.TestCase):
    def test_untrusted_bytes(self):
        with TemporaryDirectory() as d, patch.dict(os.environ, FLOODAI_MODEL_DIR=d):
            with self.assertRaises(ValueError):
                bundles.load("../koshi")
            with self.assertRaises(FileNotFoundError):
                bundles.load("koshi")
            Path(d, "koshi_bundle.joblib").write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError, "Unrecognized"):
                bundles.load("koshi")

    def test_local_artifacts(self):
        if not os.environ.get("FLOODAI_MODEL_DIR"):
            self.skipTest("Set FLOODAI_MODEL_DIR for private integration tests")
        for key in bundles.PINS:
            with self.subTest(basin=key):
                b = bundles.load(key)
                self.assertIs(b, bundles.load(key))
                self.assertEqual(set(b["model_order"]), set(b["tree_models"]) | {"res_mlp"})
                self.assertEqual(b["meta_ridge"].n_features_in_, 6)
                self.assertEqual(len(set(b["feature_cols"])), len(b["feature_cols"]))
                for name, model in b["tree_models"].items():
                    count = len(model.feature_names_) if name == "catboost" else model.n_features_in_
                    self.assertEqual(count, len(b["feature_cols"]), name)
