"""Domain notice browser regression with real built pages served under simulated HTTPS hosts.
No external requests, DNS changes, or live learner actions."""
from pathlib import Path
import json, time
from urllib.parse import urlsplit, unquote
from playwright.sync_api import sync_playwright, expect

SITE = Path(__file__).resolve().parent
LEGACY = "sarkaripe.pages.dev"
NEW = "www.justmockai.com"
PREVIEW = "migration-preview.sarkaripe.pages.dev"
APEX = "justmockai.com"
HOSTS = {LEGACY, NEW, APEX, PREVIEW}
NOTICE = "#domain-migration-notice"
NEW_NAVIGATION_REFERRERS = []

def route_local(route):
    url = urlsplit(route.request.url)
    if url.hostname not in HOSTS:
        route.abort()
        return
    if url.hostname == NEW and route.request.is_navigation_request():
        NEW_NAVIGATION_REFERRERS.append(route.request.headers.get("referer"))
    # Local synthetic weekly API: exercise the real consumer's start and result
    # lifecycle without contacting a production endpoint or creating a shared entry.
    if url.hostname == LEGACY and url.path.startswith("/test-weekly-fixture/"):
        path = url.path.removeprefix("/test-weekly-fixture")
        now = int(time.time() * 1000)
        data = {
            "/weekly/current": {"exam":{"id":"fixture-week"}},
            "/weekly/start": {"token":"a"*64, "exam":{"id":"fixture-week"}},
            "/weekly/state": {
                "section":1, "serverNow":now, "sectionEndsAt":now+300000,
                "questions":[{"id":"fixture-"+str(i),"stem":"Fixture question "+str(i),
                              "options":{"A":"Alpha","B":"Beta","C":"Gamma","D":"Delta"}} for i in range(40)]},
            "/weekly/submit": {"score":0,"correct":0,"wrong":0,"skipped":160,"shared":False},
        }.get(path)
        route.fulfill(status=200 if data is not None else 404,content_type="application/json",body=json.dumps(data or {}))
        return
    if url.hostname == LEGACY and url.path == "/weekly-competition.html" and url.query == "migration_fixture=1":
        html=(SITE/"weekly-competition.html").read_text(encoding="utf-8").replace('name="weekly-endpoint" content=""','name="weekly-endpoint" content="/test-weekly-fixture"')
        route.fulfill(status=200,content_type="text/html",body=html)
        return
    relative = unquote(url.path).lstrip("/")
    target = (SITE / relative).resolve()
    if not target.is_relative_to(SITE):
        route.abort()
        return
    if target.is_dir():
        target = target / "index.html"
    elif not target.exists() and not target.suffix:
        target = target.with_suffix(".html")
    if target.is_file():
        route.fulfill(path=str(target))
    else:
        route.fulfill(status=404, body="Not found")

def inspect(page, path, host=LEGACY):
    page.goto("https://" + host + path, wait_until="domcontentloaded")
    notice = page.locator(NOTICE)
    if host != LEGACY:
        expect(notice).to_have_count(0)
        return
    expect(notice).to_be_visible(timeout=10000)
    expect(notice).to_have_accessible_name("Website address update")
    expect(notice).to_contain_text("We’ve moved to JustMockAI.")
    expect(notice).to_contain_text("this address remains available.")
    expect(notice.get_by_role("link",name="Open www.justmockai.com")).to_be_visible()
    expect(notice.get_by_role("link",name="Back up supported Nursing and SSC study records before switching")).to_have_attribute("href","/study-backup.html")
    assert page.evaluate("""()=>{const n=document.querySelector('#domain-migration-notice'),r=n.getBoundingClientRect(),m=n.nextElementSibling;return m?.tagName==='MAIN'&&r.x>=-1&&r.right<=innerWidth+1&&r.top>=-1&&r.bottom<=m.getBoundingClientRect().top+1&&getComputedStyle(n).backgroundColor==='rgb(139, 29, 43)'&&getComputedStyle(n).color==='rgb(255, 255, 255)'}""")
    assert notice.evaluate("""n=>Array.from(n.querySelectorAll('a')).every(a=>a.getBoundingClientRect().height>=(innerWidth<=700?44:32))""")
    link=notice.get_by_role("link",name="Open www.justmockai.com")
    link.focus()
    # Use a keyboard modality to exercise the visible focus style.
    page.keyboard.press("Tab")
    page.keyboard.press("Shift+Tab")
    expect(link).to_be_focused()
    assert link.evaluate("a=>getComputedStyle(a).outlineStyle!=='none'")

with sync_playwright() as playwright:
    browser=playwright.chromium.launch()
    for width in (1440,390,320):
        context=browser.new_context(viewport={"width":width,"height":900}, reduced_motion="reduce",service_workers="block",is_mobile=width<700,has_touch=width<700)
        context.route("**/*",route_local)
        page=context.new_page()
        inspect(page,"/?exam=nursing")
        page.evaluate("localStorage.setItem('migration-test-sentinel','keep')")
        inspect(page,"/exams?exam=ssc&library=1")
        assert page.evaluate("localStorage.getItem('migration-test-sentinel')")=="keep"
        # Dynamic navigation may change the route; link is refreshed before activation.
        page.evaluate("history.pushState({},'', '/exams?exam=ssc&library=1&chapter=quant-arithmetic&attempt=private&access_token=secret#exam-main')")
        link=page.locator(NOTICE).get_by_role("link",name="Open www.justmockai.com")
        link.focus()
        page.keyboard.press("Tab")
        page.keyboard.press("Shift+Tab")
        expect(link).to_have_attribute("href","https://www.justmockai.com/exams?exam=ssc&library=1&chapter=quant-arithmetic#exam-main")
        expect(link).to_have_attribute("referrerpolicy","no-referrer")
        assert page.url.startswith("https://"+LEGACY+"/"),"unexpected redirect"
        link.click()
        expect(page).to_have_url("https://www.justmockai.com/exams?exam=ssc&library=1&chapter=quant-arithmetic#exam-main")
        assert NEW_NAVIGATION_REFERRERS and NEW_NAVIGATION_REFERRERS[-1] is None,"source query leaked via Referer"
        expect(page.locator(NOTICE)).to_have_count(0)
        # Actual chapter-practice consumer: banner hidden only once real options mount.
        page.goto("https://"+LEGACY+"/exams?exam=ssc&library=1&chapter=quant-arithmetic",wait_until="domcontentloaded")
        expect(page.locator("#ssc-question-reader.ssc-practice-reader .ssc-practice-options")).to_be_visible(timeout=30000)
        expect(page.locator(NOTICE)).to_be_hidden()
        inspect(page,"/exams?exam=ssc&library=1")
        # use the real shared simulator session interface, with no test attempt or camera.
        page.evaluate("SarkariPeExamInstructions.beginSession()")
        expect(page.locator(NOTICE)).to_be_hidden()
        page.evaluate("document.body.dataset.mockFocus='false'")
        expect(page.locator(NOTICE)).to_be_hidden()
        page.evaluate("SarkariPeExamInstructions.endSession()")
        expect(page.locator(NOTICE)).to_be_visible()
        inspect(page,"/master-series.html")
        page.evaluate("SarkariPeExamInstructions.beginSession()")
        expect(page.locator(NOTICE)).to_be_hidden()
        page.evaluate("SarkariPeExamInstructions.endSession()")
        expect(page.locator(NOTICE)).to_be_visible()
        # Actual weekly competition consumer with a local synthetic endpoint.
        page.goto("https://"+LEGACY+"/weekly-competition.html?migration_fixture=1",wait_until="domcontentloaded")
        expect(page.locator(NOTICE)).to_be_visible()
        page.get_by_role("button",name="Check availability").click()
        expect(page.locator("#weekly-consent")).to_be_visible()
        page.locator("#weekly-agree").check()
        page.get_by_role("button",name="Start exam",exact=True).click()
        expect(page.locator("#weekly-exam .option").first).to_be_visible()
        expect(page.locator(NOTICE)).to_be_hidden()
        page.once("dialog",lambda dialog:dialog.accept())
        page.get_by_role("button",name="Submit exam",exact=True).click()
        expect(page.locator("#weekly-result")).to_be_visible()
        expect(page.locator(NOTICE)).to_be_visible()
        for path in ("/study-backup.html","/about.html","/disclaimer","/ssc/","/norcet/mock-tests/"):
            inspect(page,path)
        for host in (NEW,APEX,PREVIEW):
            inspect(page,"/exams?exam=ssc&library=1",host)
            inspect(page,"/ssc/",host)
        context.close()
    browser.close()
print("Legacy-only notice: 1440/390/320px, keyboard focus, link security, destination/preview isolation, no-referrer, actual SSC practice and weekly mock isolation passed.")
