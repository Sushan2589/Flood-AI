"""Browser smoke suite for a configured local API. No actual alerts or external navigation."""
import sys

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8914"


def exercise(browser, width):
    page = browser.new_page(viewport={"width": width, "height": 844}, reduced_motion="reduce")
    page.set_default_timeout(120000)
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    for route in ("index", "monitor", "forecast", "intelligence", "warnings", "about"):
        page.goto(f"{BASE}/{route}.html")
        if route not in ("index", "about"):
            page.locator("[data-loaded]").wait_for()
        assert page.evaluate("document.body.scrollWidth <= innerWidth"), route
        if route == "index" and width < 900:
            page.locator("#menu").focus()
            page.keyboard.press("Enter")
            assert page.locator("nav").is_visible()
            page.keyboard.press("Escape")
            assert not page.locator("nav").is_visible()
        if route == "monitor":
            page.locator(".links button").first.click()
            assert page.locator("#locations button").nth(1).get_attribute("aria-pressed") == "true"
            page.locator("#closer").click()
            page.locator("#locations button").nth(1).click()
            page.locator("#basin").select_option("koshi")
            page.locator("[data-loaded]").wait_for()
            assert "Saptakoshi" in page.locator("#locations").inner_text()
        if route == "forecast":
            assert page.locator("#basin").input_value() == "koshi"
            page.get_by_text("14 days", exact=True).click()
            page.locator("#scrub").press("Home")
            assert "Modeled" in page.locator("#value").inner_text()
            page.locator("#scrub").press("End")
            assert "Forecast" in page.locator("#value").inner_text()
        if route == "intelligence":
            assert page.locator("details").count() == 6
            page.locator("summary").last.click()
            assert page.locator("details").last.locator("p").first.is_visible()
            assert page.get_by_text("Weighted contribution", exact=False).last.is_visible()
        if route == "warnings":
            assert "Delivery disabled" in page.locator("main").inner_text()
    page.route("**/snapshots/*.json" if "Flood-AI" in BASE else "**/api/*", lambda route: route.fulfill(status=503, json={"detail": "Test failure"}))
    page.goto(BASE + "/warnings.html")
    page.get_by_text("Retry data request").wait_for()
    assert page.locator("a[href='tel:1155']").is_visible()
    assert not errors, errors
    print(width, "OK")
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        instance = pw.chromium.launch()
        for size in (1440, 390):
            exercise(instance, size)
        instance.close()
