import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from download_history import days_in, download
from services.model_inputs import Day


def sample(day, q=1):
    return Day(day, .5, 2, q, 4, 1, 2, 12, 4, 0, 14, .3)


class ArchiveTests(unittest.TestCase):
    def test_cache_and_missing_dates(self):
        rows = [sample(day) for day in days_in(2000)]
        self.assertEqual(len(rows), 366)
        with TemporaryDirectory() as directory, patch("download_history.collect", return_value=rows) as collect:
            path = Path(directory)
            self.assertEqual(download(2000, path), rows)
            self.assertEqual(download(2000, path), rows)
            collect.assert_called_once()
            file = path / "2000.csv"
            file.write_text(file.read_text().splitlines()[0])
            with self.assertRaises(ValueError):
                download(2000, path)


class LearningTests(unittest.TestCase):
    def test_future_change_is_not_a_feature(self):
        from services.learning import samples
        rows = [sample(day) for day in days_in(2000)[:8]]
        x, _ = samples(rows)
        rows[-1] = sample(rows[-1].day, 900)
        second, y = samples(rows)
        self.assertTrue(x.equals(second))
        self.assertEqual(y.iloc[0], 900)
        with self.assertRaises(ValueError):
            samples(rows[:4]+rows[5:])

    def test_boundaries(self):
        import pandas as pd
        from services.learning import masks
        dates = pd.Index([day for year in range(2019, 2024) for day in days_in(year)])
        train, val, test = masks(dates)
        self.assertEqual(str(dates[train][-1]), "2019-12-30")
        self.assertEqual(str(dates[val][0]), "2020-01-01")
        self.assertEqual(str(dates[val][-1]), "2022-12-30")
        self.assertEqual(str(dates[test][0]), "2023-01-01")

    def test_metrics(self):
        import numpy as np
        from importlib.util import find_spec
        if not find_spec("sklearn"):
            self.skipTest("Optional model dependencies missing")
        from benchmark import flag_stats, flow_stats, paired_interval
        observed = np.array([False, True, True])
        flags = np.array([True, False, True])
        self.assertEqual(flag_stats(observed, flags), dict(hits=1, missed=1, false_flags=1))
        self.assertEqual(flow_stats(np.array([1., 7.]), np.array([2., 4.]))["mae"], 2)
        self.assertEqual(paired_interval(np.zeros(30)), [0., 0.])

    def test_validation_choices_ignore_holdout(self):
        from unittest.mock import patch
        import numpy as np
        from importlib.util import find_spec
        if not find_spec("sklearn"):
            self.skipTest("Optional model dependencies missing")
        from sklearn.dummy import DummyClassifier, DummyRegressor
        from services.learning import samples
        from train import train

        rows = [sample(d, 8 if d.day % 2 else 1)
                for year in range(2019, 2024) for d in days_in(year)]
        x, y = samples(rows)

        def fit(labels):
            choices = ({"flowModel": DummyRegressor()}, {"scoreModel": DummyClassifier()})
            with patch("train.candidates", return_value=choices):
                return train(x, labels)

        one = fit(y)
        altered = y.copy()
        altered.loc[[d.year == 2023 for d in y.index]] = 12345
        two = fit(altered)
        for task in one:
            self.assertEqual(one[task]["validation"], two[task]["validation"])
            name = one[task]["winner"]
            a, b = [result[task]["fitted"][name] for result in (one, two)]
            if task == "flow":
                np.testing.assert_equal(a.predict(x), b.predict(x))
            else:
                np.testing.assert_equal(a.predict_proba(x), b.predict_proba(x))
