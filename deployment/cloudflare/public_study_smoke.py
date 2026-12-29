"""Inspect native public study pages in the packaged candidate (no deployment)."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent / "public"
ORIGIN = "https://sarkaripe.pages.dev"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def check_page(page, width, route, canonical):
    response = page.goto(route, wait_until="domcontentloaded")
    assert response and response.status == 200, route
    assert page.locator("h1").count() == 1, route
    assert page.locator("link[rel=canonical]").get_attribute("href") == canonical, route
    assert page.locator("meta[name=robots][content*=noindex]").count() == 0, route
    dims = page.evaluate("""() => ({
      actual: document.documentElement.clientWidth,
      width: document.documentElement.scrollWidth,
      body: document.body.scrollWidth,
      main: document.querySelector('main').getBoundingClientRect().toJSON()
    })""")
    assert dims["actual"] == width and max(dims["width"], dims["body"]) <= width + 1, (route, dims)
    assert dims["main"]["left"] >= -1 and dims["main"]["right"] <= width + 1, (route, dims)
    for link in page.locator(".public-study-card>a").all():
        box = link.bounding_box()
        assert box and box["height"] >= 44 and box["x"] >= 0 and box["x"]+box["width"] <= width+1, (route, box)
    detail = page.locator(".study-example details").first
    if detail.count():
        assert not detail.get_attribute("open"), route
        summary = detail.locator("summary")
        assert summary.bounding_box()["height"] >= 44, route
        summary.click()
        assert detail.evaluate("(el)=>el.open"), route
        summary.click()
        assert not detail.evaluate("(el)=>el.open"), route
    if page.locator(".public-study-card>a").count():
        item = page.locator(".public-study-card>a").first
        item.focus()
        assert item.evaluate("(el)=>el===document.activeElement"), route
        if width == 1440:
            item.hover()
            card = item.locator("..")
            page.wait_for_timeout(220)
            assert card.evaluate("(el)=>getComputedStyle(el).transform") != "none", route


def main():
    locs = [node.text for node in ET.parse(ROOT/"sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    ss = [url for url in locs if url.startswith(ORIGIN + "/ssc/")]
    assert len(ss) == 21
    # Verify existing native Nursing and legal pages along with every new SSC route.
    routes = ss + [url for url in locs if url.startswith(ORIGIN+"/nursing/")
                   or urlsplit(url).path in ("/norcet/mock-tests/", "/study-directory", "/about",
                                             "/contact", "/editorial", "/privacy", "/terms")]
    headers = (ROOT/"_headers").read_text()
    assert "/*\n" in headers and "X-Robots-Tag: noindex" in headers
    for url in ss:
        assert url + "\n  ! X-Robots-Tag" in headers, url
    assert "/ssc/*\n  ! X-Robots-Tag" not in headers
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=ROOT))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        base = "http://127.0.0.1:" + str(server.server_port)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for width in (320, 390, 1440):
                context = browser.new_context(viewport={"width": width, "height": 900}, java_script_enabled=False)
                # Keep the offline candidate test independent of external tracking, fonts and media.
                context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base)
                              else route.abort())
                page = context.new_page()
                for canonical in routes:
                    path = urlsplit(canonical).path
                    target = path if path.endswith("/") else path + ".html"
                    check_page(page, width, base + target, canonical)
                context.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    print(f"Native public study pages and policies: {len(routes)} routes at 320, 390 and 1440px; metadata, grid, focus and examples passed.")


if __name__ == "__main__":
    main()
