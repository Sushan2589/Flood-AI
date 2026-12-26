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
