"""Smoke-test each public snapshot against the checked-in, dated results."""
from pathlib import Path
import json
import sys

from playwright.sync_api import sync_playwright

base = sys.argv[1] if len(sys.argv) > 1 else "https://sushan2589.github.io/Flood-AI/"
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1366, "height": 820})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(base, wait_until="domcontentloaded")
    page.locator(".intro .action").click()
    page.locator("[data-loaded]").wait_for()
    for file in sorted((Path(__file__).resolve().parents[1] / "site/snapshots").glob("*.json")):
        data = json.loads(file.read_text())
        result = page.request.get(base + "snapshots/" + file.name)
        assert result.ok and result.json() == data
        page.select_option("#basin", file.stem)
        page.locator("[data-loaded]").wait_for()
        assert "Saved AI forecast" in page.inner_text("#status")
        assert data["target"] in page.inner_text("#status")
        assert page.locator("#locations button").count() == len(data["sites"])
        print(file.stem, "verified", flush=True)
    page.get_by_text("Check latest modeled flow").click()
    page.wait_for_function("document.querySelector('aside .status').textContent.includes('m³/s') || document.querySelector('aside .status').textContent.includes('unavailable')")
    print(page.locator('aside .status').inner_text(), flush=True)
    assert not errors, errors
    browser.close()
