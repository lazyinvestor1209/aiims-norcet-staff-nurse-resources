"""Inspect native public study pages in the packaged candidate (no deployment)."""
from functools import partial
import gzip
import io
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit, quote
from xml.etree import ElementTree as ET
from playwright.sync_api import sync_playwright
from crawler_links import short_title
from public_index_policy import PUBLIC_ORIGINS, RAILWAY_PUBLIC_ROUTES, public_rule, validate_public_index_policy

ROOT = Path(__file__).resolve().parent / "public"
ORIGIN = "https://www.justmockai.com"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_head(self):
        # Model compressed delivery separately from the original worst-case
        # uncompressed fixture. Production Cloudflare negotiates br;
        # gzip is a reproducible local compression proxy.
        path = Path(self.translate_path(self.path))
        if path.is_dir():
            path = path / "index.html"
        if (self.headers.get("X-SarkariPe-Lab-Encoding") == "gzip"
                and "gzip" in self.headers.get("Accept-Encoding", "")
                and path.is_file()
                and path.suffix.lower() in (".html", ".css", ".js", ".json", ".svg", ".xml", ".md", ".txt")):
            body = gzip.compress(path.read_bytes(), compresslevel=6, mtime=0)
            self.send_response(200)
            self.send_header("Content-Type", self.guess_type(str(path)))
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return io.BytesIO(body)
        return super().send_head()


def check_page(page, width, route, canonical):
    # Geometry depends on all local stylesheets; DOMContentLoaded can fire
    # before style loading finishes on these script-free pages.
    response = page.goto(route, wait_until="load")
    assert response and response.status == 200, route
    assert page.locator("h1").count() == 1, route
    assert len(page.title()) < 70, (route, page.title())
    if page.locator("base").count():
        for href in page.locator("a[href]").evaluate_all("els => els.map(e => e.getAttribute(\'href\'))"):
            assert not href or href.startswith(("/", "#")) or urlsplit(href).scheme, (route, href)
    assert page.locator("link[rel=canonical]").get_attribute("href") == canonical, route
    assert page.locator("meta[name=robots][content*=noindex]").count() == 0, route
    assert page.locator('footer a[href="/disclaimer"]').count() == 1, route
    assert "Verify exam details on official government websites." in page.locator("footer").inner_text(), route
    if canonical == ORIGIN + "/contact":
        form = page.get_by_role("form", name="Study resource request")
        assert form.count() == 1 and form.get_attribute("action") == "mailto:visionorbitmedia@gmail.com", route
        assert form.get_by_label("Which exam are you preparing for?").is_visible()
        assert form.get_by_label("What resource would help you most?").is_visible()
        assert form.get_by_role("button", name="Open email draft").bounding_box()["height"] >= 44
        assert form.locator("textarea").get_attribute("maxlength") == "1000"
        # No actual mailto navigation or email send during public browser checks.
    assert page.locator('a[href*="instagram.com/sarkaripe."]').count() == 0, route
    if canonical.startswith(ORIGIN + "/ssc/"):
        link = page.locator('footer a[href="https://www.instagram.com/justmockai.exams/"]')
        assert link.count() == 1 and link.is_visible() and link.inner_text() == "Exams Instagram", route
    if canonical == ORIGIN + "/contact":
        community = page.get_by_role("navigation", name="Public community channels")
        links = community.locator("a")
        assert [link.get_attribute("href") for link in links.all()] == [
            "https://www.instagram.com/justmockai.exams/", "https://instagram.com/justmockai.nursing", "https://t.me/sarkaripenursing"], route
        assert [link.inner_text() for link in links.all()] == ["Exams Instagram", "Nursing Instagram", "Telegram"], route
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
    if canonical == ORIGIN + "/norcet/mock-tests/":
        metrics = json.loads((ROOT/"study-metrics.json").read_text())
        active = metrics["masterSeries"]["records"]
        mains = [r for r in active if r["profile"] == "norcet-mains-practice"]
        assert mains
        assert page.locator("h1").inner_text() == "Free NORCET 12 Mains Mock Tests"
        assert page.title() == "Free NORCET 12 Mains Mock Tests (2027) | JustMockAI"
        main = page.locator("main")
        summary = f'{len(mains)} full NORCET Mains mock tests are published, with {sum(r["scoreable"] for r in mains):,} scored practice question slots.'
        assert summary in main.inner_text()
        assert main.get_by_role('heading',name='Published full tests',exact=True).count()==1
        assert 'Upcoming papers unlock at the published IST start time' in main.inner_text()
        for phrase in ("160 nursing questions", "180 minutes", "four sections of 40 questions",
                       "45 minutes per section", "minus one-third mark", "2027 preparation", "not a claim about a future official notice"):
            assert phrase in main.inner_text(), phrase
        cards = main.locator(".public-study-card>a")
        assert cards.count() == len(active)
        def stable(r):
            if r.get("paperId")=="norcet-mains-new-year-2027-special":
                assert r["profile"]=="norcet-mains-practice" and r["format"]=="nursing-json-v1" and r["number"] is None and r["path"]=="Mock-Tests/norcet-mains-new-year-2027-special-v1.json"
                return "/norcet/mock-tests/norcet-mains-new-year-2027-special/"
            assert isinstance(r["number"],int)
            return "/norcet/mock-tests/" + ("mock-" if r["profile"]=="norcet-mains-practice" else "prelims-mock-") + f'{r["number"]:03d}/'
        paths = cards.evaluate_all("els=>els.map(e=>e.getAttribute('href'))")
        assert paths == [stable(r) for r in active]
        first = main.get_by_role("link", name="Open Full Mock Test", exact=True)
        assert first.count() == 1 and first.is_visible()
        assert first.get_attribute("href") == stable(mains[0])
        assert page.locator("base").get_attribute("href")=="../../"
        assert page.locator(".master-topbar").count()==1
        assert page.locator("#norcet-native-guide").is_visible()
    if canonical == ORIGIN+"/nursing/":
        chapters=json.loads((ROOT/"study-metrics.json").read_text())["chapters"]
        assert page.locator("#library").is_visible() and not page.locator("#home").is_visible()
        assert page.locator("h1").inner_text()=="Nursing chapter library"
        expected={"/nursing/"+c["id"].lower()+"/" for c in chapters}
        observed=set(page.locator("#chapters a").evaluate_all("els=>els.map(el=>el.getAttribute('href'))"))
        assert expected==observed and len(expected)==36, observed
        assert page.locator("base").get_attribute("href")=="../"
    if canonical.startswith(ORIGIN+"/nursing/") and canonical!=ORIGIN+"/nursing/":
        chapters=json.loads((ROOT/"study-metrics.json").read_text())["chapters"]
        chapter=next(c for c in chapters if canonical==ORIGIN+"/nursing/"+c["id"].lower()+"/")
        assert page.title()==short_title(chapter["name"]+" | Nursing MCQs & Revision | JustMockAI")
        intro=page.locator("#chapter-guide-intro")
        assert intro.is_visible() and len(intro.inner_text())>20
        assert page.locator(".study-example").count()==0
        guide=page.locator("#chapter-source-guide")
        guide.locator("summary").click()
        if chapter["id"]!="General-Knowledge-and-Aptitude":
            assert guide.get_by_role("link",name="Practise the original question bank",exact=True).is_visible()
            assert guide.locator('a[href^="https://"]').first.is_visible()
        assert guide.locator('a[href^="/nursing/"]').first.is_visible()
        guide.locator("summary").click()
    if canonical.startswith(ORIGIN + "/nursing/"):
        links = page.locator("main").get_by_role("link",name="Free NORCET full mock tests",exact=True)
        assert links.count() == 1 and links.is_visible()
        assert urlsplit(links.evaluate("e=>e.href")).path == "/norcet/mock-tests/"
    if canonical == ORIGIN + "/about":
        for label, href in (("Open Library", "./exams.html?exam=ssc&library=1"),
                            ("My Progress", "./exams.html?exam=ssc&progress=1"),
                            ("View Study Metrics", "./exams.html?exam=ssc&metrics=1"),
                            ("Open Mock Tests", "./exams.html?exam=all&mocks=1")):
            link = page.locator("main").get_by_role("link", name=label, exact=True)
            assert link.count() == 1 and link.is_visible() and link.get_attribute("href") == href, label
        assert page.locator('main a[href="ssc/"], main a[href="ssc/mock-tests/"], main a[href="./ssc/"], main a[href="./ssc/mock-tests/"]').count() == 0
    if canonical == ORIGIN+"/ssc/mock-tests/":
        data=json.loads((ROOT/"ssc-catalog.json").read_text())
        groups={}
        for mock in data["mocks"]: groups.setdefault(mock["seriesId"],[]).append(mock)
        compare=page.locator(".ssc-series-comparison")
        assert compare.count()==1 and compare.is_visible()
        assert compare.get_by_role("heading",name="Compare published SSC mock test patterns").count()==1
        rows=compare.locator("[data-ssc-series-profile]")
        assert rows.count()==len(groups)
        assert set(rows.evaluate_all("els=>els.map(e=>e.dataset.sscSeriesProfile)"))==set(groups)
        assert "not a guarantee of the official 2027 pattern" in compare.inner_text()
        for pid,mocks in groups.items():
            row=compare.locator('[data-ssc-series-profile="'+pid+'"]')
            series=row.locator("h3>a")
            assert series.get_attribute("href")=="/ssc/mock-tests/"+pid+"/"
            assert series.inner_text()==mocks[0]["seriesTitle"]
            assert row.locator(".ssc-comparison-count").inner_text()==f'{len(mocks)} published {"mock" if len(mocks)==1 else "mocks"}'
            assert f'{mocks[0]["questions"]} questions · {mocks[0]["minutes"]} minutes' in row.locator(".ssc-comparison-format").inner_text()
            source=row.locator(".ssc-comparison-source>a")
            assert source.count()==1 and source.get_attribute("href").startswith("https://") and source.get_attribute("rel")=="noopener noreferrer"
            r=series.bounding_box()
            assert r and r["height"]>=44 and r["x"]>=0 and r["x"]+r["width"]<=width+1,(pid,width,r)
        assert compare.locator('a[href*=".md"], a[href*="?paper="]').count()==0
        assert page.locator("#ssc-native-guide h1").count()==1
    if canonical.startswith(ORIGIN + "/ssc/chapters/"):
        guide=page.locator("#ssc-native-guide")
        assert guide.is_visible() and guide.locator("h1").count()==1
        assert guide.locator(".study-example").count()==0
        assert "Available practice topics" in guide.inner_text() and "Reviewed references:" in guide.inner_text()
        assert guide.locator('a[href^="https://"]').count()>0
    if urlsplit(canonical).path in RAILWAY_PUBLIC_ROUTES:
        guide=page.locator("#railway-native-guide")
        assert guide.is_visible() and guide.locator("h1").count()==1
        assert guide.locator('a[href*="092025-CEN.pdf#page=28"]').count()==1
        for phrase in ("100 questions in 90 minutes", "General Science: 25", "Mathematics: 25", "Reasoning: 30",
                       "Current Affairs: 20", "one-third mark", "CEN 09/2025"):
            assert phrase in guide.inner_text(), (canonical, phrase)
        assert "not a claim about the next recruitment notice" in guide.inner_text()
        assert page.locator('meta[name="railway-native-paper"]').count()==0
        if urlsplit(canonical).path=="/railway/mock-tests/":
            manifest=json.loads((ROOT/"railway-manifest.json").read_text())
            assert guide.locator("ul[data-ssc-fallback] a").count()==len(manifest["mocks"])
            assert guide.locator("ul[data-ssc-fallback] a").evaluate_all("els=>els.map(e=>e.getAttribute('href'))")==[
                "/railway/mock-tests/"+m["id"]+"/" for m in manifest["mocks"]]
            assert "English or Hindi" in guide.inner_text()
        else:
            assert guide.get_by_role("link",name="Open free Railway Group D mock tests",exact=True).is_visible()
    detail = page.locator(".study-example details").first
    if detail.count():
        assert not detail.get_attribute("open"), route
        summary = detail.locator("summary")
        summary_box = summary.bounding_box()
        assert summary_box and summary_box["height"] >= 44, (route, width, summary_box,
            summary.evaluate("(el)=>({minHeight:getComputedStyle(el).minHeight,display:getComputedStyle(el).display})"))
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


def check_fresh_home_inventory(browser, base):
    """Prove the new Home startup does not require the full question inventory."""
    full = json.loads((ROOT/"study-metrics.json").read_text())
    summary = json.loads((ROOT/"study-home-metrics.json").read_text())
    assert summary["sourceCommit"] == full["sourceCommit"]
    assert summary["totals"] == full["totals"] and summary["missionGoal"] == full["missionGoal"]
    assert summary["homeSummary"] is True
    assert len(gzip.compress((ROOT/"study-home-metrics.json").read_bytes())) < len(gzip.compress((ROOT/"study-metrics.json").read_bytes())) / 3
    for target, selector in (("/index.html?exam=nursing", "#daily-study .daily-progress-label"),
                             ("/exams.html?exam=all", "#home .exam-family-grid")):
        with browser.new_context(viewport={"width":360,"height":800}) as context:
            context.route("**/*", lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
            context.add_init_script("""(()=>{
              const original=window.fetch.bind(window);let release;const hold=new Promise(r=>release=r);
              window.__inventoryRequests=[];window.__releaseFullInventory=release;
              window.fetch=(input,init)=>{
                const path=new URL(typeof input==='string'?input:input.url||String(input),location.href).pathname;
                if(/study-(?:home-)?metrics[.]json$|site-catalog[.]json$|NORCET-Full-Chapter-Index[.]md$/.test(path))
                  window.__inventoryRequests.push({path,boot:document.documentElement.dataset.workspaceBoot||null,ready:document.readyState});
                if(path.endsWith('/study-metrics.json'))return hold.then(()=>original(input,init));
                return original(input,init);
              };
            })()""")
            page=context.new_page()
            page.goto(base+target,wait_until="domcontentloaded")
            page.locator(selector).first.wait_for(state="visible",timeout=30000)
            assert not page.locator("#workspace-startup").count(),target
            requested=page.evaluate("window.__inventoryRequests")
            assert sum(row["path"].endswith("/study-home-metrics.json") for row in requested)==1,requested
            assert next(row for row in requested if row["path"].endswith("/study-home-metrics.json"))["ready"]=="loading",requested
            assert not any(row["path"].endswith("/study-metrics.json") and row["boot"] for row in requested),requested
            assert not any(row["path"].endswith("/site-catalog.json") for row in requested),requested
            assert not any(row["path"].endswith("/NORCET-Full-Chapter-Index.md") for row in requested),requested
            if "exam=nursing" in target:
                expected=sum(full["totals"][k] for k in ("mcq","mock","pyq","imported","embedded"))
                assert int(page.locator("#mcq-total").text_content().replace(",",""))==expected
                page.evaluate("window.__releaseFullInventory()")
                page.locator("#chapter-insights-panel summary").first.click()
                page.locator("#chapter-insights-panel .learning-actions > a").first.wait_for(state="visible",timeout=30000)
            else:
                assert page.locator('.exam-family-count[data-family="nursing"]').text_content().replace(",","")==str(full["missionGoal"]["distinctParserKeys"])+" questions"
                page.evaluate("window.__releaseFullInventory()")
    # Failed lightweight artifact must retain the previous full path.
    with browser.new_context(viewport={"width":360,"height":800}) as context:
        context.route("**/*", lambda r:r.continue_() if r.request.url.startswith(base) and not r.request.url.endswith("/study-home-metrics.json") else r.abort())
        page=context.new_page()
        page.goto(base+"/index.html?exam=nursing",wait_until="domcontentloaded")
        page.locator("#daily-study .daily-progress-label").wait_for(state="visible",timeout=30000)
        # The Home shell can render its lightweight progress indicator before
        # the fallback inventory completes; require the actual precise result
        # within a bounded interval, rather than assuming same-task hydration.
        page.wait_for_function("studyInventory?.homeSummary!==true && !!studyInventory?.chapters?.length",timeout=30000)
        page.locator("#daily-study [data-action-kind=quick]").wait_for(state="visible",timeout=30000)
        assert page.evaluate("studyInventory?.homeSummary!==true && !!studyInventory?.chapters?.length")
        expected=sum(full["totals"][k] for k in ("mcq","mock","pyq","imported","embedded"))
        assert int(page.locator("#mcq-total").text_content().replace(",",""))==expected
        assert not page.locator("#workspace-startup").count()
    # Real inventory keys must still drive returning learner revision.
    record=next(r for c in full["chapters"] for r in c["records"] if r["scoreable"]>5 and r["category"]=="mcq")
    saved={"goal":50,"days":{},"outcomes":{},"banks":{record["path"]:{"questions":{record["questionKeys"][0]:{"right":False,"due":"2020-01-01"}},"total":record["scoreable"],"last":"2020-01-01"}}}
    with browser.new_context(viewport={"width":360,"height":800}) as context:
        context.route("**/*", lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
        # Returning learners now use the same fast public-count projection.
        # Deliberately hold the full inventory to verify startup and ensure
        # no personalized recommendation is guessed from missing question keys.
        routine_bytes=json.dumps(saved)
        context.add_init_script("localStorage.setItem('nursing-routine-v1',"+json.dumps(routine_bytes)+");")
        context.add_init_script("""(()=>{
          const original=window.fetch.bind(window);let release;const hold=new Promise(r=>release=r);
          window.__inventoryRequests=[];window.__releaseFullInventory=release;
          window.fetch=(input,init)=>{
            const path=new URL(typeof input==='string'?input:input.url||String(input),location.href).pathname;
            if(/study-(?:home-)?metrics[.]json$|site-catalog[.]json$|NORCET-Full-Chapter-Index[.]md$/.test(path))
              window.__inventoryRequests.push({path,boot:document.documentElement.dataset.workspaceBoot||null,ready:document.readyState});
            if(path.endsWith('/study-metrics.json'))return hold.then(()=>original(input,init));
            return original(input,init);
          };
        })()""")
        page=context.new_page()
        page.goto(base+"/index.html?exam=nursing",wait_until="domcontentloaded")
        page.locator("#daily-study .daily-progress-label").wait_for(state="visible",timeout=30000)
        page.get_by_text("Loading your personal practice recommendations…",exact=True).wait_for(state="visible",timeout=30000)
        page.wait_for_function("window.__inventoryRequests.some(row=>row.path.endsWith('/study-metrics.json'))",timeout=30000)
        assert not page.locator("#workspace-startup").count()
        assert page.evaluate("studyInventory?.homeSummary===true")
        requested=page.evaluate("window.__inventoryRequests")
        summary_requests=[row for row in requested if row["path"].endswith("/study-home-metrics.json")]
        full_requests=[row for row in requested if row["path"].endswith("/study-metrics.json")]
        # A saved routine explicitly disables parser-time preloading. The
        # summary is requested on demand while the workspace is still held.
        assert page.evaluate("SarkariPeExams.earlyHomeInventory()===null")
        assert len(summary_requests)==1 and summary_requests[0]["boot"] and summary_requests[0]["ready"] in ("interactive","complete"),requested
        assert len(full_requests)==1 and not full_requests[0]["boot"],requested
        assert not any(row["path"].endswith("/site-catalog.json") for row in requested),requested
        assert not any(row["path"].endswith("/NORCET-Full-Chapter-Index.md") for row in requested),requested
        expected=sum(full["totals"][k] for k in ("mcq","mock","pyq","imported","embedded"))
        assert int(page.locator("#mcq-total").text_content().replace(",",""))==expected
        assert page.locator("#daily-study [data-action-kind]").count()==0
        # Read-only Home hydration must preserve the exact saved learner record.
        # Also reject any new attempt, score history, mark, or completion key.
        learner_snapshot="""()=>Object.fromEntries(Object.keys(localStorage)
          .filter(k=>/^(nursing-routine-v1$|nursing-attempt-v1:|nursing-test-history-v1:|nursing-marks-v1$|nursing-completion-v1$)/.test(k))
          .map(k=>[k,localStorage.getItem(k)]))"""
        assert page.evaluate(learner_snapshot)=={"nursing-routine-v1":routine_bytes}
        page.evaluate("window.__releaseFullInventory()")
        mistakes=page.locator("#daily-study [data-action-kind=mistakes]")
        mistakes.wait_for(state="visible",timeout=30000)
        assert page.evaluate("studyInventory?.homeSummary!==true && !!studyInventory?.chapters?.length")
        assert mistakes.count()==1 and "1 questions to try again" in mistakes.text_content()
        assert mistakes.evaluate("""(el,path)=>{const url=new URL(el.href);return url.pathname===SarkariPeStudyRoutes.nativePath(path)&&url.searchParams.get('session')==='mistakes'}""",record["path"])
        revision=page.locator("#daily-study [data-action-kind=revision]")
        assert revision.count()==1 and "1 questions ready to revise across 1 topics" in revision.text_content()
        assert revision.evaluate("""(el,path)=>{const url=new URL(el.href);return url.pathname===SarkariPeStudyRoutes.nativePath(path)&&url.searchParams.get('session')==='review'}""",record["path"])
        assert page.evaluate(learner_snapshot)=={"nursing-routine-v1":routine_bytes}
    print("Fresh Home inventory: exact counts, no blocking full/catalog request, full challenge, summary failure and returning-learner revision passed.",flush=True)


def check_mobile_lab(browser, base):
    # Cold mobile lab observations, not Google field Core Web Vitals or a
    # claim about actual 4G connections. Capture measured values from Chromium.
    routes = (
        ("/nursing/nursing-foundations/", ORIGIN + "/nursing/nursing-foundations/"),
        ("/ssc/", ORIGIN + "/ssc/"),
        ("/index.html?exam=nursing", ORIGIN + "/?exam=nursing"),
        ("/exams.html?exam=all", ORIGIN + "/exams?exam=all"),
    )
    # Retain raw baseline and measure compressed delivery separately.
    for encoding, (target, canonical) in (
        [("identity", route) for route in routes[2:]]
        + [("gzip", route) for route in routes]
    ):
        context = browser.new_context(viewport={"width":360, "height":800}, is_mobile=True, has_touch=True,
                                      extra_http_headers={"X-SarkariPe-Lab-Encoding":encoding})
        context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        console_errors = []
        page.on("console", lambda message: console_errors.append(
            {"text":message.text,"url":message.location.get("url","")}) if message.type == "error" else None)
        page.add_init_script("""(() => {
          window.__lab = {cls:0,lcp:null,element:null};
          new PerformanceObserver(list => {
            for (const e of list.getEntries()) if (!e.hadRecentInput) window.__lab.cls += e.value;
          }).observe({type:'layout-shift',buffered:true});
          new PerformanceObserver(list => {
            for (const e of list.getEntries()) {
              window.__lab.lcp = e.startTime;
              window.__lab.element = e.element ? {tag:e.element.tagName,id:e.element.id,classes:e.element.className?.toString().slice(0,150)} : null;
            }
          }).observe({type:'largest-contentful-paint',buffered:true});
        })()""")
        cdp = context.new_cdp_session(page)
        cdp.send("Network.enable")
        cdp.send("Network.setCacheDisabled", {"cacheDisabled":True})
        cdp.send("Network.emulateNetworkConditions", {"offline":False,"latency":150,
            "downloadThroughput":200000,"uploadThroughput":93750,"connectionType":"cellular4g"})
        response = page.goto(base+target, wait_until="load", timeout=90000)
        assert response and response.status == 200, target
        page.wait_for_function("!document.documentElement.dataset.workspaceBoot && document.querySelector('main')", timeout=30000)
        page.locator("h1:visible").first.wait_for(state="visible", timeout=30000)
        assert page.locator("h1:visible").count() == 1, target
        assert page.locator("link[rel=canonical]").count() == 1, target
        assert page.locator("link[rel=canonical]").get_attribute("href") == canonical, target
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), target
        page.wait_for_timeout(1000)
        measured = page.evaluate("""() => {
          const nav=performance.getEntriesByType('navigation')[0];
          const entries=[nav,...performance.getEntriesByType('resource')];
          return {...window.__lab,load:nav.loadEventEnd,encodedBytes:entries.reduce((n,e)=>n+e.encodedBodySize,0),
            decodedBytes:entries.reduce((n,e)=>n+e.decodedBodySize,0),
            largestResources:entries.filter(e=>e.encodedBodySize>0).sort((a,b)=>b.encodedBodySize-a.encodedBodySize).slice(0,5).map(e=>({path:new URL(e.name).pathname,bytes:e.encodedBodySize,end:Math.round(e.responseEnd)}))};
        }""")
        measured["lcpBand"] = ("good" if measured["lcp"] <= 2500 else
                               "needs improvement" if measured["lcp"] <= 4000 else "poor") if measured["lcp"] is not None else "unmeasured"
        # External requests are deliberately aborted by the offline fixture.
        local_console = [e for e in console_errors if e["url"].startswith(base) or
                         (not e["url"] and "ERR_FAILED" not in e["text"])]
        print("360px simulated 4G lab", encoding, target, json.dumps(measured), flush=True)
        assert measured["lcp"] is not None, (target, measured)
        assert not errors and not local_console, (target, errors, local_console)
        assert measured["cls"] <= 0.1, (target, measured)
        context.close()


def main():
    locs = [node.text for node in ET.parse(ROOT/"sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    ss = [url for url in locs if url.startswith(ORIGIN + "/ssc/")]
    assert len(ss) == 21
    assert {url for url in locs if url.startswith(ORIGIN + "/railway/")} == {ORIGIN + p for p in RAILWAY_PUBLIC_ROUTES}
    # Verify existing native Nursing and legal pages along with every new SSC route.
    routes = ss + [url for url in locs if urlsplit(url).path in RAILWAY_PUBLIC_ROUTES] + [url for url in locs if url.startswith(ORIGIN+"/nursing/")
                   or urlsplit(url).path in ("/norcet/mock-tests/", "/about",
                                             "/contact", "/editorial", "/privacy", "/terms", "/disclaimer")]
    headers = (ROOT/"_headers").read_text()
    assert "/*\n" in headers and "X-Robots-Tag: noindex" in headers
    validate_public_index_policy(ROOT)
    for url in routes:
        for origin in PUBLIC_ORIGINS:
            rule = public_rule(origin + urlsplit(url).path)
            if urlsplit(url).path in RAILWAY_PUBLIC_ROUTES and origin != ORIGIN:
                assert rule is None, (origin, url)
            else:
                assert rule and rule + "\n  ! X-Robots-Tag" in headers, url
    assert "/ssc/*\n  ! X-Robots-Tag" not in headers
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=ROOT))
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        base = "http://127.0.0.1:" + str(server.server_port)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for width in (320, 360, 390, 1440):
                context = browser.new_context(viewport={"width": width, "height": 900}, java_script_enabled=False)
                # Keep the offline candidate test independent of external tracking, fonts and media.
                context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base)
                              else route.abort())
                page = context.new_page()
                for canonical in routes:
                    path = urlsplit(canonical).path
                    target = path if path.endswith("/") else path + ".html"
                    check_page(page, width, base + target, canonical)
                response = page.goto(base + "/exams.html?exam=all", wait_until="domcontentloaded")
                assert response and response.status == 200
                # The single meaningful CTA goes directly to the canonical
                # real SSC Home, with no duplicate directory shortcuts.
                open_ssc=page.get_by_role("link", name="Open SSC workspace", exact=True)
                assert open_ssc.is_visible() and open_ssc.get_attribute("href")=="./ssc/"
                assert page.locator('#exam-main a[href="./ssc/"]').count()==1
                assert page.locator('#exam-main a[href="./ssc/mock-tests/"]').count()==0
                response = page.goto(base + "/study-directory.html", wait_until="domcontentloaded")
                assert response and response.status == 200
                assert page.locator("#library").is_visible() and page.locator("#chapters a").count()==36
                assert page.locator("meta[name=robots][content*=noindex]").count()==1
                assert page.locator("link[rel=canonical]").get_attribute("href")==ORIGIN+"/nursing/"
                assert page.locator(".policy-header").count()==0
                context.close()
                # Verify actual interactive home and exam-filter controls without modifying study state.
                context = browser.new_context(viewport={"width": width, "height": 900})
                context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base)
                              else route.abort())
                page = context.new_page()
                response = page.goto(base + "/exams.html?exam=all", wait_until="domcontentloaded")
                assert response and response.status == 200
                page.get_by_role("link", name="Open SSC ›", exact=True).wait_for(state="visible", timeout=30000)
                assert page.get_by_role("link", name="Open SSC ›", exact=True).get_attribute("href")=="./ssc/"
                assert page.locator('#exam-main a[href="./ssc/"]').count()==1
                assert page.locator('#exam-main a[href="./ssc/mock-tests/"]').count()==0
                assert page.get_by_role("link", name="Open Nursing ›", exact=True).is_visible()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                response = page.goto(base + "/exams.html?exam=all&mocks=1", wait_until="domcontentloaded")
                assert response and response.status == 200
                filters = page.get_by_role("group", name="Filter by exam")
                filters.wait_for(state="visible", timeout=30000)
                for name in ("All exams", "SSC", "Railway", "Nursing"):
                    control = filters.get_by_role("button", name=name, exact=True)
                    assert control.is_visible() and control.bounding_box()["height"] >= 44
                    assert control.locator('svg[aria-hidden="true"][focusable="false"]').count() == 1
                filters.get_by_role("button", name="Nursing", exact=True).click()
                assert filters.get_by_role("button", name="Nursing", exact=True).get_attribute("aria-pressed") == "true"
                assert page.locator('.ts-card img[src^="./exam-icon-ssc.svg"]').count() == 0
                assert page.locator('.ts-card img[src^="./exam-icon-nursing.svg"]').count() >= 1
                assert page.locator('.ts-card a[href="./norcet/mock-tests/"]').count() >= 1
                railway = filters.get_by_role("button", name="Railway", exact=True)
                railway.press("Enter")
                assert railway.get_attribute("aria-pressed") == "true"
                assert page.locator(".ts-card").count()==1
                assert page.locator(".ts-card").get_by_role("link",name="Open Series ›").get_attribute("href")=="./railway/mock-tests/"
                assert page.locator("[data-upcoming-family=railway]").is_visible()
                assert page.locator("[data-upcoming-family=railway] a,[data-upcoming-family=railway] button").count()==0
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                ssc = filters.get_by_role("button", name="SSC", exact=True)
                ssc.press("Enter")
                assert ssc.get_attribute("aria-pressed") == "true"
                assert page.locator('.ts-card img[src="./exam-icon-ssc.svg?v=2-violet-book-check"]').count() >= 1
                assert page.locator('.ts-card img[src^="./exam-icon-nursing.svg"]').count() == 0
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                # Same canonical chapter and real reader when opened directly or
                # through the current chapter library. Exercise only this isolated browser.
                anatomy = "/nursing/anatomy-and-physiology/"
                # Exact clean library route, same native cards and learner identity.
                page.goto(base+"/nursing/",wait_until="domcontentloaded")
                page.locator('.chapter-card a[href="./nursing/anatomy-and-physiology/"]').first.wait_for(state="visible",timeout=30000)
                page.locator("#count",has_text="36 of 36 chapters").wait_for(state="visible",timeout=30000)
                assert urlsplit(page.url).path=="/nursing/" and page.locator("#library").is_visible()
                assert not page.locator("#home").is_visible()
                assert page.locator(".studio-nav a[aria-current=page]").first.inner_text()=="Library"
                assert page.locator("link[rel=canonical]").get_attribute("href")==ORIGIN+"/nursing/"
                assert page.locator("meta[name=robots][content*=noindex]").count()==0
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                page.goto(base+"/nursing/?q=Respiratory",wait_until="domcontentloaded")
                page.locator("#count",has_text="1 of 36 chapters").wait_for(state="visible",timeout=30000)
                assert page.locator('#chapters .chapter-card a[href="./nursing/respiratory-system/"]').is_visible()
                assert page.locator("link[rel=canonical]").get_attribute("href")==ORIGIN+"/nursing/"
                assert page.locator("meta[name=robots][content*=noindex]").count()==1
                # Preserve the legacy interactive query entry (not a second UI).
                page.goto(base+"/?exam=nursing&library=1",wait_until="domcontentloaded")
                page.locator('.chapter-card a[href="./nursing/anatomy-and-physiology/"]').first.wait_for(state="visible",timeout=30000)
                before=page.evaluate("""()=>{
                  const prior="Chapters/Nursing-Foundations/README.md";
                  localStorage.setItem("nursing-last",prior);
                  localStorage.setItem("nursing-recent-v1",JSON.stringify([{path:prior}]));
                  localStorage.setItem("fixture-keep-original","preserve");
                  return Object.fromEntries(Object.entries(localStorage));
                }""")
                page.goto(base+anatomy, wait_until="domcontentloaded")
                page.locator("body.reader-ready #reader").wait_for(state="visible",timeout=30000)
                assert page.locator("#reader").get_attribute("data-surface") == "overview"
                assert page.locator('meta[name="nursing-native-source"]').get_attribute("content") == "Chapters/Anatomy-and-Physiology/README.md"
                assert page.locator('link[rel="canonical"]').get_attribute("href") == ORIGIN+anatomy
                assert page.locator('meta[name="robots"][content*=noindex]').count() == 0
                assert page.title()=="Anatomy and Physiology | Nursing MCQs & Revision | JustMockAI"
                after=page.evaluate("Object.fromEntries(Object.entries(localStorage))")
                assert after["nursing-last"]=="Chapters/Anatomy-and-Physiology/README.md"
                assert json.loads(after["nursing-recent-v1"])==[{"path":"Chapters/Anatomy-and-Physiology/README.md"},{"path":"Chapters/Nursing-Foundations/README.md"}]
                expected={"nursing-last","nursing-recent-v1"}
                assert {k:v for k,v in after.items() if k not in expected}=={k:v for k,v in before.items() if k not in expected}
                title=page.locator("#reader-title").inner_text()
                assert page.locator("#chapter-source-guide").count()==1
                assert page.locator(".policy-header").count()==0
                assert page.locator(".topbar").count()==1
                page.goto(base+"/?exam=nursing&library=1",wait_until="domcontentloaded")
                target=page.locator('.chapter-card a[href="./nursing/anatomy-and-physiology/"]').first
                target.wait_for(state="visible",timeout=30000)
                target.click()
                page.locator("body.reader-ready #reader").wait_for(state="visible",timeout=30000)
                assert urlsplit(page.url).path==anatomy
                assert page.title()=="Anatomy and Physiology | Nursing MCQs & Revision | JustMockAI"
                assert page.locator("#reader-title").inner_text()==title
                assert page.locator("#chapter-source-guide").count()==1
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                # The generated old hash is still a valid exact source alias;
                # its verified redirect retains session/search and fragment.
                manifest=json.loads((ROOT/"native-nursing-study-routes.json").read_text())["routes"]
                old=next(route for route,source in manifest.items() if source=="Chapters/Respiratory-System/README.md")
                page.goto(base+old+"?session=saved#chapter",wait_until="domcontentloaded")
                page.locator("body.reader-ready #reader").wait_for(state="visible",timeout=30000)
                target=urlsplit(page.url)
                assert target.path=="/nursing/respiratory-system/" and target.query=="session=saved" and target.fragment=="chapter"
                assert page.locator('meta[name="nursing-native-source"]').get_attribute("content")=="Chapters/Respiratory-System/README.md"
                assert page.locator('meta[name="robots"][content*=noindex]').count()==1
                # Direct Nursing mock URL is the existing real master-series
                # workspace, not a second static directory. No synthetic answers
                # or camera access are needed for the route parity check.
                page.evaluate("()=>{localStorage.setItem('sarkarpe-exam-v1','ssc');localStorage.setItem('sarkaripe-theme-preset-v1','ember')}")
                native_mock=base+"/norcet/mock-tests/"
                page.goto(native_mock,wait_until="domcontentloaded")
                actual=page.locator("#catalog .card[data-paper]:not([data-archived])")
                actual.first.wait_for(state="visible",timeout=30000)
                expected=json.loads((ROOT/"study-metrics.json").read_text())["masterSeries"]["records"]
                assert sorted(actual.evaluate_all("els=>els.map(e=>e.dataset.paper)"))==sorted(r["path"] for r in expected)
                assert page.url==native_mock and page.title()=="Free NORCET 12 Mains Mock Tests (2027) | JustMockAI"
                assert page.locator("main h1").inner_text()=="Free NORCET 12 Mains Mock Tests"
                assert page.locator(".master-topbar").is_visible() and page.locator("#norcet-native-guide").is_visible()
                assert page.locator("#catalog .public-study-card").count()==0
                assert page.locator("#workspace-startup").count()==0
                assert page.locator("html").get_attribute("data-exam")=="nursing"
                assert page.locator("html").get_attribute("data-theme-preset")=="ember"
                assert page.locator("meta[name=robots][content*=noindex]").count()==0
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
                if width==390:
                    actual.first.get_by_role("button",name="Open Mock Test",exact=True).click()
                    dialog=page.locator("dialog.exam-instructions[open]")
                    dialog.wait_for(state="visible",timeout=10000)
                    dialog.get_by_role("button",name="Cancel",exact=True).click()
                    # Cancel consumes the same-document history entry before another navigation.
                    page.wait_for_function("!document.querySelector('#catalog').inert && history.state?.justmockMasterView?.view==='catalog'",timeout=3000)
                    assert page.locator("#exam").is_hidden() and page.locator("#norcet-native-guide").is_visible()
                    record=next(r for r in expected if r["profile"]=="norcet-mains-practice" and r["number"]==4)
                    paper=record["path"]
                    page.goto(native_mock+"mock-004/",wait_until="domcontentloaded")
                    selected=page.locator(f'#catalog .card[data-paper="{paper}"]')
                    assert selected.locator(".exam-series-card-title").inner_text(timeout=30000)=="NORCET 12 · 2027 Mains Full Mock 04"
                    selected.wait_for(state="visible",timeout=30000)
                    assert selected.get_attribute("data-paper")==paper
                    assert page.locator("base").get_attribute("href")=="../../../"
                    assert page.locator("link[rel=canonical]").get_attribute("href")==ORIGIN+"/norcet/mock-tests/"
                    assert page.locator("meta[name=robots][content*=noindex]").count()==1
                    assert page.locator("#exam").is_hidden()
                    page.goto(base+"/master-series.html?paper="+quote(paper,safe=""),wait_until="domcontentloaded")
                    page.locator('#catalog .card[data-paper="'+paper+'"]').wait_for(state="visible",timeout=30000)
                    assert page.locator("meta[name=robots][content*=noindex]").count()==1
                    assert page.locator("html").get_attribute("data-theme-preset")=="ember"
                    assert page.locator("#exam").is_hidden()
                    # Project-prefix assets must resolve within the exact legacy
                    # deployment root, not the server root or the nested route.
                    project="/aiims-norcet-staff-nurse-resources/"
                    context.route("**"+project+"**",lambda route:route.fulfill(response=route.fetch(url=route.request.url.replace(project,"/",1))))
                    page.goto(base+project+"norcet/mock-tests/",wait_until="domcontentloaded")
                    page.locator("#catalog .card[data-paper]").first.wait_for(state="visible",timeout=30000)
                    assert page.evaluate("new URL('./study-metrics.json',document.baseURI).pathname")==project+"study-metrics.json"
                    assert page.locator("html").get_attribute("data-exam")=="nursing"
                    assert page.locator("meta[name=robots][content*=noindex]").count()==1
                    assert page.locator("link[rel=canonical]").get_attribute("href")==ORIGIN+"/norcet/mock-tests/"
                # Restore the prior test's expected default theme before SSC.
                page.evaluate("localStorage.removeItem('sarkaripe-theme-preset-v1');localStorage.removeItem('nursing-theme')")
                # Native chapter URL renders one shared practice reader and an
                # optional concise revision guide, without static answer leakage.
                chapter=base+"/ssc/chapters/quant-geometry/"
                page.goto(chapter,wait_until="domcontentloaded")
                reader=page.locator("#ssc-question-reader")
                reader.locator("button",has_text="Check answer").wait_for(state="visible",timeout=30000)
                assert page.url == chapter
                assert page.locator("link[rel=canonical]").get_attribute("href") == ORIGIN+"/ssc/chapters/quant-geometry/"
                assert page.locator("meta[name=robots][content*=noindex]").count()==0
                assert page.locator("h1:visible").count()==1
                assert page.locator("#ssc-native-guide .study-example").count()==0
                disclosure=page.locator(".ssc-native-guide-disclosure")
                assert disclosure.count()==1 and disclosure.is_visible() and not disclosure.get_attribute("open")
                assert not page.locator("#ssc-native-guide").is_visible()
                assert page.locator("#ssc-question-reader").count()==1
                summary=disclosure.locator("summary");summary.focus();summary.press("Enter")
                assert disclosure.get_attribute("open") is not None
                assert "Reviewed references:" in page.locator("#ssc-native-guide").inner_text()
                assert not page.locator("#ssc-native-guide [data-ssc-fallback]").first.is_visible()
                assert page.locator("#ssc-native-guide .ssc-native-guide-title").count()==0
                summary.press("Enter")
                assert page.locator("#exam-navigation [aria-current=page]").inner_text()=="Library"
                assert "Triangle ABC has AB=8 cm" in reader.inner_text()
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),width
                # Record a synthetic answer in the isolated browser context,
                # then open a legacy query bookmark and verify history/identity.
                reader.get_by_role("radio",name="D. Angle A").check()
                reader.get_by_role("button",name="Check answer").click()
                reader.get_by_text("Correct",exact=True).wait_for(state="visible")
                legacy=base+"/exams.html?exam=ssc&library=1&chapter=quant-geometry"
                page.goto(legacy,wait_until="domcontentloaded")
                page.locator("#ssc-question-reader .ssc-prior-practice").wait_for(state="visible",timeout=30000)
                assert page.url==legacy
                assert page.locator("link[rel=canonical]").get_attribute("href")==ORIGIN+"/ssc/chapters/quant-geometry/"
                assert page.locator("meta[name=robots][content*=noindex]").count()==1
                # The legacy UI also points back to the canonical chapter.
                chooser=page.locator(".ssc-topic-chooser")
                chooser.locator("summary").click()
                topic=chooser.get_by_role("link",name="Triangle Midsegments",exact=False)
                topic.click()
                page.locator("#ssc-question-reader").get_by_text("In triangle ABC",exact=False).wait_for(state="visible",timeout=30000)
                assert page.url.startswith(chapter+"?topic=triangle-midsegments")
                assert page.locator("link[rel=canonical]").get_attribute("href")==ORIGIN+"/ssc/chapters/quant-geometry/"
                assert page.locator("meta[name=robots][content*=noindex]").count()==1
                # Historical native index.html alias loads the identical real
                # chapter/topic; it remains nonindexable with clean canonical.
                alias=chapter+"index.html?topic=triangle-midsegments"
                page.goto(alias,wait_until="domcontentloaded")
                page.locator("#ssc-question-reader").get_by_text("In triangle ABC",exact=False).wait_for(state="visible",timeout=30000)
                assert page.url==alias
                assert page.locator("link[rel=canonical]").get_attribute("href")==ORIGIN+"/ssc/chapters/quant-geometry/"
                assert page.locator("meta[name=robots][content*=noindex]").count()==1
                # The user-reported History route has exactly one reader as well.
                history=base+"/ssc/chapters/ga-history/"
                page.goto(history,wait_until="domcontentloaded")
                page.locator("#ssc-question-reader button",has_text="Check answer").wait_for(state="visible",timeout=30000)
                assert page.locator("#ssc-question-reader").count()==1
                assert page.locator("#ssc-native-guide .study-example").count()==0
                assert not page.locator("#ssc-native-guide").is_visible()
                assert page.locator("h1:visible").count()==1
                if width==390:
                    for guide_route in ("/ssc/","/ssc/mock-tests/"):
                        page.goto(base+guide_route,wait_until="domcontentloaded")
                        page.locator(".ssc-native-guide-disclosure").wait_for(state="visible",timeout=30000)
                        assert not page.locator("#ssc-native-guide").is_visible()
                        assert page.locator("h1:visible").count()==1
                        if guide_route=="/ssc/mock-tests/":
                            assert page.locator(".ssc-series-comparison").count()==1
                            assert not page.locator(".ssc-series-comparison").is_visible()
                            page.locator(".ssc-native-guide-disclosure>summary").click()
                            comparison=page.locator(".ssc-series-comparison")
                            assert comparison.is_visible() and comparison.locator("[data-ssc-series-profile]").count()>0
                            assert page.locator("h1:visible").count()==1
                            profile=comparison.locator("h3>a").first
                            target=urlsplit(profile.evaluate("e=>e.href")).path
                            profile.click()
                            assert urlsplit(page.url).path==target
                            page.locator(".ssc-mock-series").wait_for(state="visible",timeout=30000)
                            assert page.locator("h1:visible").count()==1
                    for guide_route in RAILWAY_PUBLIC_ROUTES:
                        page.goto(base+guide_route,wait_until="domcontentloaded")
                        disclosure=page.locator(".ssc-native-guide-disclosure")
                        disclosure.wait_for(state="visible",timeout=30000)
                        assert page.locator("#railway-native-guide").count()==1
                        assert not page.locator("#railway-native-guide").is_visible()
                        assert page.locator("h1:visible").count()==1
                        assert page.locator("link[rel=canonical]").get_attribute("href")==ORIGIN+guide_route
                        assert page.locator("meta[name=robots][content*=noindex]").count()==0
                        if guide_route=="/railway/mock-tests/":
                            manifest=json.loads((ROOT/"railway-manifest.json").read_text(encoding="utf-8"))
                            expected=["/railway/mock-tests/"+mock["id"]+"/" for mock in manifest["mocks"]]
                            assert expected and len(set(expected))==len(expected)
                            cards=page.locator(".railway-mock-series .exam-series-card")
                            assert cards.count()==len(expected), (cards.count(), expected)
                            links=cards.get_by_role("link",name="Open Mock Test",exact=True)
                            assert links.count()==len(expected)
                            observed=links.evaluate_all("els=>els.map(e=>new URL(e.href).pathname)")
                            assert sorted(observed)==sorted(expected), (observed, expected)
                            assert all(link.is_visible() for link in links.all())
                            assert page.locator(".railway-mock-series .practice-window-countdown").count()==0
                        disclosure.locator("summary").click()
                        assert page.locator("#railway-native-guide").is_visible()
                        assert page.locator('#railway-native-guide a[href*="092025-CEN.pdf#page=28"]').is_visible()
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
                    # A failed verified question shard must not hide the static
                    # revision/reference fallback, and Retry must restore one UI.
                    shards="**/ssc-data/v2/*.json"
                    def fail_shard(route):
                        if route.request.url.endswith("/manifest.json"):route.continue_()
                        else:route.abort()
                    page.route(shards,fail_shard)
                    page.goto(history,wait_until="domcontentloaded")
                    page.locator("#ssc-question-reader button",has_text="Retry").wait_for(state="visible",timeout=30000)
                    assert page.locator("#ssc-native-guide").is_visible()
                    assert page.locator("#ssc-native-guide .study-example").count()==0
                    page.unroute(shards,fail_shard)
                    page.locator("#ssc-question-reader button",has_text="Retry").click()
                    page.locator("#ssc-question-reader button",has_text="Check answer").wait_for(state="visible",timeout=30000)
                    assert not page.locator("#ssc-native-guide").is_visible()
                    assert page.locator("#ssc-question-reader").count()==1
                context.close()
            check_fresh_home_inventory(browser, base)
            check_mobile_lab(browser, base)
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
    print(f"Native public study pages and policies: {len(routes)} routes at 320, 360, 390 and 1440px; metadata, grid, focus and examples passed.")


if __name__ == "__main__":
    main()
