"""Bounded JSON-first Nursing runtime and exact legacy fallback in a clean browser."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import quote, unquote, urlsplit
import json, re, unicodedata
from playwright.sync_api import sync_playwright, expect

site=Path(__file__).resolve().parent
cache=site/"nursing-canonical-cache"
index=json.loads((cache/"index.json").read_text(encoding="utf-8"))
metrics=json.loads((site/"study-metrics.json").read_text(encoding="utf-8"))
assert index["sourceCommit"]==metrics["sourceCommit"]
assert len(index["enabledBankIds"])==3 and len(index["entries"])==3
assert index["enabledBankIds"]==index["registry"]["candidateBankIds"]

def native_path(source):
    def slug(value):
        text=unicodedata.normalize("NFKD",value).lower()
        text=re.sub(r"[\u0300-\u036f]","",text)
        return re.sub(r"[^a-z0-9]+","-",text).strip("-")[:72].rstrip("-") or "study"
    h=14695981039346656037
    for byte in source.encode():
        h=((h^byte)*1099511628211)&((1<<64)-1)
    parts=source.removeprefix("Chapters/").split("/")
    return "/nursing/"+slug(parts[0])+"/study/"+slug(parts[1])+"/"+slug(parts[-1].removesuffix(".md"))+f"-{h:016x}/"

server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(site)))
Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}"
def ready(page):
    expect(page.locator("#status")).to_have_text(re.compile(r"^Live source"),timeout=30000)
    expect(page.locator("#practice[data-scoreable=true]")).to_be_visible()
    expect(page.locator(".practice-question-count")).to_have_text("20 questions available for practice.")
    expect(page.locator("#practice .quiz-config input[type=number]")).to_have_value("20")

def exercise(browser,row,entry,width):
    source=row["legacyPath"]
    native=native_path(source)
    assert (site/native.strip("/")/"index.html").is_file()
    doc=json.loads((cache/entry["bankFile"]).read_text(encoding="utf-8"))
    q=doc["questions"][0]
    ctx=browser.new_context(viewport={"width":width,"height":900},device_scale_factor=1)
    requests=[]
    mode={"bank":False,"legacy":False,"manifest":False,"holdNative":False}
    held_native=[]
    def handle(route):
        url=urlsplit(route.request.url)
        if url.netloc!=urlsplit(base).netloc:
            route.abort();return
        raw=unquote(url.path)
        requests.append(raw)
        if mode["holdNative"] and raw==native and route.request.is_navigation_request():
            held_native.append(route);return
        if mode["manifest"] and raw=="/native-nursing-study-routes.json":
            route.abort();return
        if mode["bank"] and raw.endswith("/"+entry["bankFile"]):
            route.fulfill(status=200,content_type="application/json",body="{}");return
        if mode["legacy"] and raw=="/source-cache/"+source:
            route.fulfill(status=200,content_type="text/markdown",body=(site/"source-cache"/source).read_text(encoding="utf-8")+"\nmodified fixture");return
        route.continue_()
    ctx.route("**/*",handle)
    fixture={"path":source,"id":q["legacyId"],"answer":q["key"],"stem":q["stem"],"signature":row["signature"]}
    ctx.add_init_script("""(()=>{const f=%s; if(localStorage.getItem('canonical-reader-smoke-fixture'))return;
      const attempt={signature:f.signature,selected:{[f.id]:f.answer},deadline:Date.now()+1800000,penalty:1/3,at:0,finished:false};
      localStorage.setItem('nursing-attempt-v1:'+f.path,JSON.stringify(attempt));
      localStorage.setItem('nursing-marks-v1',JSON.stringify([{path:f.path,stem:f.stem}]));
      localStorage.setItem('canonical-reader-smoke-fixture','1');
    })();""" % json.dumps(fixture))
    # Observe the old document directly instead of asking Playwright locators
    # to resolve while a new navigation is deliberately blocked. Session
    # storage here is synthetic test evidence, not a learner record.
    ctx.add_init_script("""(()=>{
          const url=new URL(location.href);
          if(!url.searchParams.has('doc'))return;
          const key='fixture-redirect-cover-nursing';
          let seen=false,lost=false;
          const inspect=()=>{
            const cover=document.getElementById('workspace-startup');
            const pending=document.documentElement?.dataset.workspaceBoot==='pending';
            if(seen&&(!cover||!pending))lost=true;
            if(cover&&pending){
              const rect=cover.getBoundingClientRect(),css=getComputedStyle(cover);
              if(rect.width>0&&rect.height>0&&css.display!=='none'&&css.visibility!=='hidden')seen=true;
            }
            return Boolean(cover&&pending);
          };
          const observer=new MutationObserver(inspect);
          observer.observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['data-workspace-boot']});
          const interval=setInterval(inspect,50);
          addEventListener('pagehide',()=>{
            const atHide=inspect(),p=new URL(location.href).searchParams;
            clearInterval(interval);observer.disconnect();
            sessionStorage.setItem(key,JSON.stringify({seen,lost,atHide,clean:p.has('study')&&!p.has('doc'),path:location.pathname}));
          },{once:true});
        })()""")
    page=ctx.new_page()
    try:
        page.goto(base+native,wait_until="domcontentloaded")
        ready(page)
        expect(page.locator("#reader")).to_have_attribute("data-canonical-bank-source","json")
        assert "/source-cache/"+source not in requests,"Successful canonical route must not fetch original Markdown"
        assert "/nursing-canonical-cache/"+entry["bankFile"] in requests
        assert "/nursing-canonical-cache/"+entry["presentationFile"] in requests
        assert "doc=" not in page.url and ".md" not in urlsplit(page.url).path
        normal=page.locator("#content").inner_html()
        attempt=page.evaluate("(p)=>localStorage.getItem('nursing-attempt-v1:'+p)",source)
        marks=page.evaluate("()=>localStorage.getItem('nursing-marks-v1')")
        expect(page.get_by_role("button",name="Resume saved attempt",exact=True)).to_be_visible()
        # Old bookmarks must resolve the identical bank and storage key before
        # resuming; no score history or attempt is created by a route conversion.
        requests.clear()
        mode["holdNative"]=True
        with page.expect_request(lambda r:urlsplit(r.url).path==native and r.is_navigation_request(),timeout=30000):
            page.goto(base+"/?doc="+quote(source,safe=""),wait_until="domcontentloaded")
        # Pump the browser while the real native response remains held.
        # DOM queries during this interval would wait for the navigation itself.
        page.wait_for_timeout(500)
        assert len(held_native)==1
        mode["holdNative"]=False
        held_native.pop().continue_()
        page.wait_for_url(base+native,timeout=30000)
        ready(page)
        expect(page.locator("#workspace-startup")).to_have_count(0)
        cover=page.evaluate("JSON.parse(sessionStorage.getItem('fixture-redirect-cover-nursing'))")
        assert cover=={"seen":True,"lost":False,"atHide":True,"clean":True,"path":"/"},cover
        expect(page.locator("#reader")).to_have_attribute("data-canonical-bank-source","json")
        assert "/source-cache/"+source not in requests
        # Old public bookmarks now resolve to the identical generated native
        # reader, without retaining a source filename in the address.
        assert page.url==base+native and "doc=" not in page.url and ".md" not in page.url
        assert page.evaluate("(p)=>SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)===p",source)
        generated=page.evaluate("(p)=>new URL(SarkariPeStudyRoutes.nativeHref(p),document.baseURI).href",source)
        assert generated==base+native and "doc=" not in generated and ".md" not in urlsplit(generated).path
        assert page.evaluate("(p)=>localStorage.getItem('nursing-attempt-v1:'+p)",source)==attempt
        assert page.evaluate("()=>localStorage.getItem('nursing-marks-v1')")==marks
        # An unknown path and held source must not become recent study or
        # affect last/attempt/history/mark records after address normalization.
        tracked="""()=>Object.fromEntries(Object.entries(localStorage).filter(([k])=>/^(nursing-last$|nursing-recent-v1$|nursing-attempt-v1:|nursing-test-history-v1:|nursing-marks-v1$)/.test(k)))"""
        retained=page.evaluate(tracked)
        unknown="Chapters/Nursing-Foundations/MCQs/URL-Normalization-Unknown-Fixture.md"
        requests.clear()
        page.goto(base+"/?doc="+quote(unknown,safe=""),wait_until="domcontentloaded")
        expect(page.locator("#status")).to_have_text("This study page could not load. Your saved progress is safe.",timeout=30000)
        assert "study=" in page.url and "doc=" not in page.url and ".md" not in page.url
        assert "/source-cache/"+unknown not in requests
        assert page.evaluate(tracked)==retained
        held=next(p for p in metrics["publicationHolds"]["paths"] if p.endswith(".md") and p!=source)
        requests.clear()
        page.goto(base+"/?doc="+quote(held,safe=""),wait_until="domcontentloaded")
        expect(page.locator("#status")).to_have_text("Temporarily unavailable",timeout=30000)
        assert "study=" in page.url and ".md" not in page.url
        assert "/source-cache/"+held not in requests
        assert page.evaluate(tracked)==retained
        # Missing route manifest must not reveal the raw filename again or
        # change identity. The clean shared alias remains a usable bookmark.
        mode["manifest"]=True;requests.clear()
        page.goto(base+"/?doc="+quote(source,safe=""),wait_until="domcontentloaded")
        ready(page)
        assert "study=" in page.url and "doc=" not in page.url and ".md" not in page.url
        assert page.evaluate("(p)=>SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)===p",source)
        assert ".md" not in page.locator("link[rel=canonical]").get_attribute("href")
        assert page.locator("meta[name=robots]").get_attribute("content")=="noindex, follow"
        assert page.evaluate("(p)=>localStorage.getItem('nursing-attempt-v1:'+p)",source)==attempt
        assert page.evaluate("()=>localStorage.getItem('nursing-marks-v1')")==marks
        mode["manifest"]=False
        page.get_by_role("button",name="Resume saved attempt",exact=True).click()
        expect(page.locator("#practice[data-view=practice]")).to_be_visible()
        assert page.evaluate("f=>{const a=JSON.parse(localStorage.getItem('nursing-attempt-v1:'+f.path));return a.signature===f.signature&&a.selected[f.id]===f.answer}",fixture)
        # Corrupt only a canonical payload. The exact retained original may be
        # used; it must render the same full source and restore the same bank.
        mode["bank"]=True;requests.clear()
        page.goto(base+native,wait_until="domcontentloaded");ready(page)
        expect(page.locator("#reader")).to_have_attribute("data-canonical-bank-source","legacy-fallback")
        assert "/source-cache/"+source in requests
        assert page.locator("#content").inner_html()==normal
        assert page.evaluate("f=>JSON.parse(localStorage.getItem('nursing-attempt-v1:'+f.path)).selected[f.id]===f.answer",fixture)
        # Corrupt both representations; do not score from unverified material.
        mode["legacy"]=True;requests.clear()
        failed_before=page.evaluate(tracked)
        page.goto(base+native,wait_until="domcontentloaded")
        expect(page.locator("#status")).to_have_text("This study page could not load. Your saved progress is safe.",timeout=30000)
        expect(page.locator("#practice[data-scoreable=true]")).to_have_count(0)
        assert page.evaluate(tracked)==failed_before
        mode["manifest"]=True;requests.clear()
        page.goto(base+"/?doc="+quote(source,safe=""),wait_until="domcontentloaded")
        expect(page.locator("#status")).to_have_text("This study page could not load. Your saved progress is safe.",timeout=30000)
        expect(page.locator("#practice[data-scoreable=true]")).to_have_count(0)
        assert "study=" in page.url and ".md" not in page.url and page.evaluate(tracked)==failed_before
        assert page.evaluate("f=>JSON.parse(localStorage.getItem('nursing-attempt-v1:'+f.path)).selected[f.id]===f.answer",fixture)
    finally:
        ctx.close()
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        for row in index["registry"]["banks"]:
            entry=next(e for e in index["entries"] if e["bankId"]==row["bankId"])
            for width in (390,1440):
                exercise(browser,row,entry,width)
        browser.close()
    print("CANONICAL NURSING RUNTIME: 3 exact banks / 60 original rows, mobile+desktop native/legacy aliases, zero successful Markdown requests, identical full presentation, preserved synthetic attempt/mark identity, digest-bound fallback, fail-closed tamper verified.")
finally:
    server.shutdown();server.server_close()
