"""Offline mounted SSC language smoke; fixture content is never published."""
import functools
import http.server
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
SCRIPTS = ["celebration.js", "result-share.js", "exam-registry.js", "practice-schedule.js", "ssc-catalog.js", "ssc-source-v2.js", "exam-instructions.js", "ssc-reader.js"]
CSS = ["exam-instructions.css", "exam-ssc-workspace.css"]


def main():
    with tempfile.TemporaryDirectory(prefix="ssc-language-") as folder:
        base = Path(folder)
        fixture_path = base / "offline-fixture.json"
        subprocess.run(["node", str(ROOT / "ssc-language.test.cjs"), "--browser-fixture", str(fixture_path)], check=True)
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        fixture_path.unlink()
        identity = fixture["id"]
        route = "/ssc/mock-tests/" + identity + "/"
        for name in SCRIPTS + CSS:
            shutil.copyfile(ROOT / name, base / name)
        data = base / "ssc-data" / "v2"
        data.mkdir(parents=True)
        (data / "manifest.json").write_text(fixture["manifest"], encoding="utf-8")
        for name, content in fixture["files"]:
            (data / name).write_text(content, encoding="utf-8")
        html = """<!doctype html><html lang="en" data-exam="ssc"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta name="viewport" content="width=device-width,initial-scale=1"><base href="/">
        <style>:root{--ink:#182133;--paper:#fff;--line:#ccd2db;--muted:#536174;--bg:#f7f8fb}*{box-sizing:border-box}body{margin:0;font:16px system-ui;color:var(--ink)}#exam-main{max-width:1200px;margin:auto;padding:12px}</style>
        """ + "".join('<link rel="stylesheet" href="/' + f + '">' for f in CSS) + "</head><body class='exam-workspace-page'><main id='exam-main' class='ssc-workspace'></main>" + "".join('<script src="/' + f + '"></script>' for f in SCRIPTS) + """
        <script>(async()=>{const loader=SarkariPeSSCSourceV2.browserLoader(),manifest=await loader.manifest(),id=manifest.mocks[0].id,profile=manifest.mocks[0].profileId,selection=SarkariPeExams.sscAttemptSelection(),data=await loader.mock(manifest,id);SarkariPeSSCReader.mountMock(document.getElementById('exam-main'),data,id,localStorage,{knownPaper:true,seriesId:profile,seriesHref:SarkariPeExams.sscMockHref(profile),...(selection?.attemptId?{attemptId:selection.attemptId}:{})});document.body.dataset.fixtureReady='yes'})().catch(e=>{document.body.dataset.fixtureError=String(e);console.error(e)})</script></body></html>"""
        (base / "index.html").write_text(html, encoding="utf-8")

        class Handler(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                if self.path.startswith("/ssc/mock-tests/"):
                    self.path = "/index.html"
                return super().do_GET()

        httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=folder))
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(**({'executable_path': os.environ['SSC_TEST_CHROMIUM']} if os.environ.get('SSC_TEST_CHROMIUM') else {}))
                for width, height, mode in [(1280, 800, "strict"), (390, 844, "flexible")]:
                    context = browser.new_context(viewport={"width": width, "height": height}, is_mobile=(width < 500), has_touch=(width < 500))
                    page = context.new_page()
                    errors = []
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    page.goto(f"http://127.0.0.1:{httpd.server_port}{route}")
                    page.wait_for_selector('body[data-fixture-ready="yes"]')
                    page.get_by_role("button", name="Open Mock Test").click()
                    page.get_by_role("button", name="Next", exact=True).click()
                    if mode == "flexible":
                        page.locator('input[name="exam-instructions-mode"][value="flexible"]').check()
                    page.locator('dialog.exam-instructions input[type="checkbox"]').check()
                    start = page.get_by_role("button", name="I am ready to begin")
                    assert start.is_disabled(), "first localized start must select a language"
                    page.locator("#exam-instructions-language").select_option("hi")
                    assert start.is_enabled()
                    start.click()
                    stem = page.locator(".ssc-mock-stem")
                    stem.wait_for()
                    assert "प्रश्न" in stem.inner_text() and "Question reasoning" not in stem.inner_text()
                    first = page.locator('input[name="ssc-mock-choice"][value="0"]')
                    first.check()
                    selector = page.locator("[data-ssc-question-language]")
                    selector.select_option("bilingual_en_hi")
                    assert "प्रश्न" in stem.inner_text() and "Question reasoning" in stem.inner_text()
                    assert first.is_checked()
                    selector.select_option("en")
                    assert "प्रश्न" not in stem.inner_text()
                    assert first.is_checked()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), "mobile language UI overflow"
                    if mode == "strict":
                        assert page.locator('button[aria-label^="Question 76,"]').count() == 0
                    if mode == "flexible":
                        palette = page.locator('button[aria-label^="Question 76,"]')
                        if not palette.is_visible():
                            disclosure = page.get_by_text("Question Navigator", exact=True)
                            if disclosure.count() and disclosure.first.is_visible():
                                disclosure.first.click()
                        palette.click()
                        assert page.locator(".ssc-language-only").inner_text().startswith("English Language")
                        assert "प्रश्न" not in stem.inner_text()
                        assert page.locator("[data-ssc-question-language]").count() == 0
                        page.locator('button[aria-label^="Question 1,"]').click()
                    if mode == "flexible":
                        # Exercise a high-scoring result on the synthetic bilingual paper.
                        page.evaluate("""() => {
                            const S=SarkariPeSSCData, a=S.load(localStorage)[0];
                            a.questionOrder.forEach((q,i)=>S.choose(a,i,q.answer));
                            a.lastIndex=0;
                            S.save(localStorage,a);
                        }""")
                    page.reload()
                    page.wait_for_selector('body[data-fixture-ready="yes"]')
                    stem.wait_for()
                    assert "प्रश्न" in stem.inner_text() and first.is_checked()
                    assert page.evaluate("localStorage.getItem(SarkariPeSSCData.languagePreferenceKey)") == "hi"
                    page.get_by_role("button", name="Submit Test", exact=True).click()
                    page.locator("dialog.exam-action-dialog").get_by_role("button", name="Submit Test", exact=True).click()
                    page.locator("dialog.exam-action-dialog").get_by_role("button", name="OK", exact=True).click()
                    result = page.locator("#ssc-mock-result")
                    result.wait_for()
                    high = mode == "flexible"
                    assert result.get_attribute("data-right") == ("100" if high else "1")
                    assert result.get_attribute("data-score") == ("200" if high else "2")
                    assert page.locator(".petals > span").count() == (90 if high else 0)
                    assert result.locator(".pace-note").count() == 5
                    if high:
                        page.reload()
                        result.wait_for()
                        assert page.locator(".petals").count() == 0
                    assert page.url.endswith(route + "result/")
                    result.locator("[data-ssc-question-language]").first.select_option("en")
                    assert "Question reasoning" in result.locator(".ssc-mock-review-card h4").first.inner_text()
                    assert result.get_by_role("link", name="Back to Mock Series").get_attribute("href") == "./ssc/mock-tests/cgl-2026-tier1/"
                    page.goto(f"http://127.0.0.1:{httpd.server_port}{route}")
                    page.wait_for_selector('body[data-fixture-ready="yes"]')
                    page.get_by_role("button", name="Open Mock Test").click()
                    page.get_by_role("button", name="Next", exact=True).click()
                    assert page.locator("#exam-instructions-language").input_value() == "hi"
                    page.locator("#exam-instructions-language").select_option("en")
                    page.locator('dialog.exam-instructions input[type="checkbox"]').check()
                    page.get_by_role("button", name="I am ready to begin").click()
                    stem.wait_for()
                    assert "Question reasoning" in stem.inner_text() and "प्रश्न" not in stem.inner_text()
                    assert page.locator("[data-ssc-question-language]").input_value() == "en"
                    previous = page.evaluate("SarkariPeSSCData.load(localStorage)")
                    assert len(previous) == 2 and sum(a["completedAt"] is not None for a in previous) == 1
                    assert page.evaluate("localStorage.getItem(SarkariPeSSCData.languagePreferenceKey)") == "en"
                    assert not errors, errors
                    context.close()
                    print(f"SSC {mode} mounted locale/answer/resume/result route at {width}px passed")
                browser.close()
        finally:
            httpd.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
