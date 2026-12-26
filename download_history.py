"""Build an ignored, resumable local archive for offline experiments."""
import csv
from dataclasses import astuple, fields
from datetime import date, timedelta
from pathlib import Path
from time import sleep
from urllib.error import HTTPError

from services.model_inputs import Day, collect
from services.telemetry import WEATHER, request

CACHE = Path(__file__).resolve().parent / "data" / "singati-v1"
ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
YEARS = range(1997, 2026)
COLUMNS = [field.name for field in fields(Day)]


def days_in(year):
    first = date(year, 1, 1)
    return [first + timedelta(days=i) for i in range((date(year+1, 1, 1)-first).days)]


def fetch(url, params):
    for attempt in range(4):
        try:
            return request(ARCHIVE if url == WEATHER else url, params)
        except OSError as exc:
            if attempt == 3 or isinstance(exc, HTTPError) and exc.code < 500 and exc.code != 429:
                raise
            sleep(2**(attempt+1))


def read_year(path, year):
    with path.open(encoding="utf8", newline="") as file:
        reader = csv.reader(file)
        if next(reader) != COLUMNS:
            raise ValueError("Unexpected archive schema")
        rows = [Day(date.fromisoformat(d), *map(float, values)) for d, *values in reader]
    if [r.day for r in rows] != days_in(year):
        raise ValueError(f"Incomplete year {year}")
    return rows


def archive():
    return [row for y in YEARS for row in read_year(CACHE / f"{y}.csv", y)]


def download(year, directory=CACHE, get=fetch):
    path = directory / f"{year}.csv"
    if not path.exists():
        days = days_in(year)
        params = dict(start_date=str(days[0]), end_date=str(days[-1]), timezone="GMT")
        rows = collect(days, params, get)
        directory.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(".tmp")
        with temp.open("w", newline="", encoding="utf8") as file:
            writer = csv.writer(file)
            writer.writerow(COLUMNS)
            writer.writerows(map(astuple, rows))
        temp.replace(path)
    return read_year(path, year)


if __name__ == "__main__":
    for year in YEARS:
        print(year, len(download(year)), flush=True)
