"""Focused release smoke for newly integrated exam-family navigation.

Uses existing Playwright setup. No question edits, accounts, payments or external services.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
POLICIES = ("about", "contact", "privacy", "terms", "refund", "delivery", "disclaimer")


class NestedPagesHandler(SimpleHTTPRequestHandler):
    """Mount website under the existing GitHub Pages project path, not host root."""
    def translate_path(self, path):
        prefix = "/aiims-norcet-staff-nurse-resources"
        if urlsplit(path).path.startswith(prefix + "/"):
            path = path[len(prefix):]
        return super().translate_path(path)

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), partial(NestedPagesHandler, directory=str(ROOT / "website")))
Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/aiims-norcet-staff-nurse-resources/"
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for width in (390, 1280):
            page = browser.new_page(viewport={"width": width, "height": 900})
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.goto(base + "exams/", wait_until="domcontentloaded")
            page.get_by_role("heading", name="Prepare for your next exam.").wait_for()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Exam chooser overflow"
            page.get_by_role("link", name="Explore SSC subjects").click()
            page.locator("#exam").wait_for()
            assert page.locator("#exam").input_value() == "cgl"
            assert page.locator("#subject option").count() == 5
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "SSC practice overflow"
            page.locator("#subject").select_option(label="Quantitative Aptitude")
            page.locator("#chapter option[value=Arithmetic]").wait_for(state="attached")
            page.locator("#chapter").select_option(label="Arithmetic")
            page.get_by_role("heading", name="Arithmetic", exact=True).wait_for()
            page.locator("#topic").select_option(label="Percentages")
            page.get_by_role("heading", name="Percentages", exact=True).wait_for()
            assert page.locator("#count").count() == 1
            page.locator("#exam").select_option("chsl")
            page.wait_for_function("document.querySelector('#exam')?.value === 'chsl' && document.querySelector('#subject')?.value === ''")
            page.get_by_role("link", name="Mock tests", exact=True).click()
            page.wait_for_function("location.hash === '#mock' && Boolean(document.querySelector('#app h1'))")
            page.get_by_role("link", name="PYQs", exact=True).click()
            page.wait_for_function("location.hash === '#pyq' && Boolean(document.querySelector('#app h1'))")
            assert page.locator(".gp-switch a[data-current=true]").inner_text() == "SSC exams"
            for slug in POLICIES:
                response = page.goto(base + f"policies/{slug}.html", wait_until="domcontentloaded")
                assert response.status == 200 and page.locator("h1").count() == 1
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), f"{slug} overflow"
            assert not errors, errors
            # The nursing engine has its existing dedicated browser coverage.
            # Confirm its backward-compatible shell links without fetching external scripts.
            page.route("https://**/*", lambda route: route.abort())
            page.goto(base, wait_until="domcontentloaded")
            assert page.get_by_role("link", name="SSC exams", exact=True).get_attribute("href") == "./exams/ssc/#practice"
            assert page.get_by_role("link", name="Privacy policy", exact=True).count() == 1
            page.close()
            print(f"GovtPrep exam-family smoke: {width}px passed")
        browser.close()
finally:
    server.shutdown()
