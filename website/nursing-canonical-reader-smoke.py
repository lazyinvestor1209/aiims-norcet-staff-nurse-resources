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
    mode={"bank":False,"legacy":False}
    def handle(route):
        url=urlsplit(route.request.url)
        if url.netloc!=urlsplit(base).netloc:
            route.abort();return
        raw=unquote(url.path)
        requests.append(raw)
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
        page.goto(base+"/?doc="+quote(source,safe=""),wait_until="domcontentloaded")
        ready(page)
        expect(page.locator("#reader")).to_have_attribute("data-canonical-bank-source","json")
        assert "/source-cache/"+source not in requests
        # Explicit old bookmarks keep their original query address, as the
        # native route rollout intentionally avoids a forced redirect. Only
        # newly generated navigation uses the clean native URL.
        assert page.evaluate("(p)=>SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)===p",source)
        generated=page.evaluate("(p)=>new URL(SarkariPeStudyRoutes.nativeHref(p),document.baseURI).href",source)
        assert generated==base+native and "doc=" not in generated and ".md" not in urlsplit(generated).path
        assert page.evaluate("(p)=>localStorage.getItem('nursing-attempt-v1:'+p)",source)==attempt
        assert page.evaluate("()=>localStorage.getItem('nursing-marks-v1')")==marks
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
        page.goto(base+native,wait_until="domcontentloaded")
        expect(page.locator("#status")).to_have_text("This study page could not load. Your saved progress is safe.",timeout=30000)
        expect(page.locator("#practice[data-scoreable=true]")).to_have_count(0)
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
