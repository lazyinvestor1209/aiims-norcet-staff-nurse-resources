"""Check generated exam surfaces with no external traffic or learner data."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
import os
from playwright.sync_api import sync_playwright, expect


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


site = Path(__file__).resolve().parent
screens = Path(os.environ.get("CROSS_EXAM_SCREENSHOTS", "/tmp/cross-exam-preview"))
screens.mkdir(parents=True, exist_ok=True)
routes = [
    ("chooser", "/exams.html?exam=all", ".exam-chooser-grid"),
    ("nursing", "/?exam=nursing", "#home .hero"),
    ("ssc", "/ssc/", ".ssc-hero"),
    ("railway", "/railway/", ".exam-family-hero"),
    ("library", "/nursing/", "#library"),
    ("ssc-library", "/exams.html?exam=ssc&library=1", ".exam-library-heading"),
    ("ssc-progress", "/ssc-progress/", ".progress-chapter-card"),
    ("railway-progress", "/exams.html?exam=railway&progress=1", ".exam-progress-grid"),
    ("nursing-progress", "/nursing-progress/", ".progress-chapter-card"),
    ("directory", "/ssc/mock-tests/", ".ts-card"),
    ("norcet-series", "/norcet/mock-tests/", ".exam-series-card"),
    ("ssc-series", "/ssc/mock-tests/cgl-2026-tier1/", ".exam-series-card"),
    ("railway-series", "/railway/mock-tests/", ".exam-series-card"),
]
widths = [320, 360, 375, 390, 430, 768, 1366, 1920]


def verify(page, name, path, selector):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.route("**/*", lambda r: r.continue_() if urlsplit(r.request.url).netloc == urlsplit(base).netloc else r.abort())
    response = page.goto(base + path)
    assert response.status == 200
    page.locator(selector).first.wait_for(state="visible")
    page.locator("#workspace-startup").wait_for(state="detached")
    for width in widths:
        page.set_viewport_size({"width": width, "height": 844 if width < 600 else 940})
        page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve())))")
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"), (name, width)
        if name == "ssc":
            expect(page.locator(".ssc-daily-study a[href*='library=1']")).to_have_count(0)
            expect(page.locator(".ssc-hero a[href*='library=1']").first).to_be_visible()
        if name.endswith("-progress") or name.endswith("library"):
            heading = page.locator(".progress-heading,.personal-heading,.library-toolbar").filter(visible=True).first
            assert heading.evaluate("e=>parseFloat(getComputedStyle(e).paddingLeft)>=10"), (name, width)
        if name.endswith("-series"):
            control = page.get_by_role("combobox", name="Mock difficulty", exact=True).bounding_box()
            card = page.locator(".exam-series-card:visible").first.bounding_box()
            assert control["height"] >= 44 and control["y"] + control["height"] <= card["y"] + 1
            right = page.locator(".exam-series-card:visible").evaluate_all("cards=>Math.max(...cards.map(c=>c.getBoundingClientRect().right))")
            assert abs(control["x"] + control["width"] - right) <= 2, (name, width, control, right)
            assert page.locator(".exam-series-card:visible").evaluate_all("""cards=>cards.length>0 && cards.every(card=>{
                const box=card.getBoundingClientRect();
                const style=getComputedStyle(card);
                return card.querySelector('.exam-free')?.textContent==='Free' &&
                  style.borderLeftWidth===style.borderRightWidth && box.left>=0 && box.right<=innerWidth+1 && card.scrollWidth<=card.clientWidth+1 &&
                  card.querySelector('h3.exam-series-card-title') && card.querySelectorAll('.mock-difficulty-badge rect').length===6
            })"""), (name, width)
        if width in (390, 1366):
            page.screenshot(path=screens/f"{name}-{width}.png", animations="disabled")
    if name.endswith("-series"):
        control = page.get_by_role("combobox", name="Mock difficulty", exact=True)
        cards = page.locator(".exam-series-card:visible")
        total = cards.count()
        before = page.evaluate("JSON.stringify(localStorage)")
        control.select_option("pending")
        expect(cards).to_have_count(page.locator('.exam-series-card[data-mock-difficulty=pending]').count())
        if not cards.count():
            expect(page.locator(".series-empty")).to_be_visible()
        control.select_option("all")
        expect(cards).to_have_count(total)
        expect(page.locator(".series-empty")).to_be_hidden()
        assert page.evaluate("JSON.stringify(localStorage)") == before
        page.emulate_media(color_scheme="dark", reduced_motion="reduce")
        page.set_viewport_size({"width": 375, "height": 812})
        page.reload()
        page.locator(selector).first.wait_for(state="visible")
        expect(page.locator("html")).to_have_attribute("data-theme", "dark")
        page.screenshot(path=screens/f"{name}-dark.png", animations="disabled")
    if name in ("chooser", "nursing", "ssc", "railway"):
        button = page.locator(".streak-check-in")
        expect(button).to_be_visible()
        button.click()
        expect(button).to_have_attribute("aria-pressed", "true")
        expect(page.locator(".petals > span")).to_have_count(18)
        page.reload()
        expect(button).to_have_attribute("aria-pressed", "true")
        expect(page.locator(".petals")).to_have_count(0)
        button.click()
        expect(button).to_have_attribute("aria-pressed", "false")
        page.emulate_media(reduced_motion="reduce")
        button.click()
        expect(button).to_have_attribute("aria-pressed", "true")
        expect(page.locator(".petals")).to_have_count(0)
        button.click()
    if name == "nursing":
        page.evaluate("""()=>{const d=emptyRoutine();d.days[localDay()]={mcq:Array.from({length:20},(_,i)=>String(i)),
            pyq:Array.from({length:10},(_,i)=>String(i)),mock:Array.from({length:20},(_,i)=>String(i))};saveRoutine(d)}""")
        for motion in ("no-preference", "reduce"):
            page.emulate_media(reduced_motion=motion)
            page.reload()
            expect(page.locator(".goal-toast")).to_contain_text("50 of 50")
            expect(page.locator(".petals > .bloom")).to_have_count(24 if motion=="no-preference" else 0)
            page.locator(".goal-toast button").click()
            expect(page.locator(".goal-toast")).to_have_count(0)
    if name == "directory":
        expect(page.locator("[data-upcoming-family] .exam-free").first).to_have_text("Free")
    assert not errors, (name, errors)
    print("PASS", name, widths, flush=True)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(site)))
    base = f"http://127.0.0.1:{server.server_port}"
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for route in routes:
                page = browser.new_page(viewport={"width": 390, "height": 844})
                verify(page, *route)
                page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
