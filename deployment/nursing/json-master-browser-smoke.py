#!/usr/bin/env python3
"""Isolated typed full-mock browser fixture. No generated public fixture or real learner storage."""
import json
import hashlib
import re
from pathlib import Path
from functools import partial
from threading import Thread
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect

site=Path(__file__).resolve().parents[2]/"website"
raw=json.loads((site/"study-metrics.json").read_text(encoding="utf-8"))
actual=raw["masterSeries"]["records"]
special_id="norcet-mains-new-year-2027-special"
# Synthetic numeric adapter fixtures use an isolated ordinary inventory. The real
# named special is checked by the separate actual-source browser test.
released=[r for r in actual if r.get("paperId")!=special_id]
assert all(r.get("format")!="nursing-json-v1" for r in released), "Unexpected typed inventory outside this exact named special"
named=[r for r in actual if r.get("paperId")==special_id]
if named:
    assert len(named)==1 and named[0].get("format")=="nursing-json-v1"
    real=(site/"master-json-data"/(named[0]["payloadDigest"]+".json")).read_bytes()
    assert hashlib.sha256(real).hexdigest()==named[0]["payloadDigest"]
else:
    assert not (site/"master-json-data").exists(), "Empty index must produce no payload assets"
raw={**raw,"masterSeries":{**raw["masterSeries"],"records":released}}
held_calendar,count=re.subn(r"(?m)^\s*const SPECIAL_RELEASE=(?:null|\{[^\n]*\});\s*$"," const SPECIAL_RELEASE=null;\n",(site/"practice-schedule.js").read_text())
assert count==1
ident="norcet-mains-100"
path="Mock-Tests/"+ident+"-v1.json"
assert not any(r["number"]==100 and r["profile"]=="norcet-mains-practice" for r in released)
chapters=sorted(c["id"] for c in raw["chapters"] if c["id"]!="General-Knowledge-and-Aptitude")
assert len(chapters)==35
labels="ABCD"
questions=[]
coverage={c["id"]:0 for c in raw["chapters"]}
for i in range(160):
    c=chapters[i%35]
    coverage[c]+=1
    questions.append({"id":ident+"-q"+str(i+1).zfill(3),"chapter":c,"topic":"Synthetic browser fixture only","difficulty":"Easy" if i%40<12 else "Medium" if i%40<32 else "Difficult","scenario":False,"origin":"original-practice","stem":"Synthetic browser question "+str(i+1),"options":dict(zip(labels,["Alpha placeholder","Beta placeholder","Gamma placeholder","Delta placeholder"])),"answer":labels[i%4],"rationales":{k:"Synthetic rationale "+k for k in labels},"references":[{"sourceId":"fixture","url":"https://www.who.int/","title":"Synthetic reference only","date":"2026","scope":"Fixture only","checked":"2026-12-31"}]})
def key(q):
    # Fixture is deliberately ASCII; same JSON serialization and FNV arithmetic.
    s=json.dumps([q["stem"],[q["options"][c] for c in labels],q["answer"]],separators=(",",":"))
    h=2166136261
    for c in s:
        h=((h^ord(c))*16777619)&0xffffffff
    return format(h,"x")+"-"+str(len(s))
payload=json.dumps({"schema":1,"kind":"nursing-json-master-paper","paperId":ident,"version":1,"profile":"norcet-mains-practice","chapterIds":chapters,"questions":questions},separators=(",",":")).encode()+b"\n"
digest=hashlib.sha256(payload).hexdigest()
record={"format":"nursing-json-v1","path":path,"title":"NORCET Mains — Full Mock 100","number":100,"category":"mock","slots":160,"scoreable":160,"questionKeys":[key(q) for q in questions],"signature":digest+"-160","profile":"norcet-mains-practice","coverage":coverage,"difficulty":{"easy":48,"medium":80,"difficult":32},"payloadDigest":digest,"payloadBytes":len(payload),"mockDifficulty":{"reviewed":True,"level":"L3","confidence":"medium"}}
raw["masterSeries"]["records"]=[*released,record]
raw["masterSeries"]["banks"]+=1
raw["masterSeries"]["slots"]+=160
def shell(which):
    # Same exact generated native shell as the existing Mains route, isolated
    # in a route response; no filesystem fixture or publication is generated.
    source=site/"norcet/mock-tests/mock-001"/which/"index.html" if which else site/"norcet/mock-tests/mock-001/index.html"
    return source.read_text(encoding="utf-8").replace("mock-001","mock-100").replace("Full Mock 001","Full Mock 100")
def consent(page,mode):
    d=page.locator("dialog.exam-instructions")
    expect(d).to_be_visible(timeout=30000)
    d.get_by_role("button",name="Next",exact=True).click()
    expect(d.get_by_role("radio",name=mode,exact=True)).to_be_checked()
    d.get_by_role("checkbox",name="I have read and understood the instructions.").check()
    d.get_by_role("button",name="I am ready to begin",exact=True).click()
    expect(page.locator("#exam")).to_be_visible(timeout=30000)
def finish(page):
    page.get_by_role("button",name="Submit Test",exact=True).click()
    d=page.locator("dialog.exam-action-dialog[open]")
    expect(d.get_by_role("heading",name="Submit Test?",exact=True)).to_be_visible()
    d.get_by_role("button",name="Submit Test",exact=True).click()
    expect(d.get_by_role("heading",name="Test Completed",exact=True)).to_be_visible(timeout=30000)
    d.get_by_role("button",name="OK",exact=True).click()
    expect(page.locator("#results")).to_be_visible(timeout=30000)
def no_overflow(page):
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(site)))
Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/"
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=__import__("os").environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE"))
        for width in (390,1280):
            with browser.new_context(viewport={"width":width,"height":844},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce",accept_downloads=True) as ctx:
                page=ctx.new_page()
                requests=[]
                page.on("request",lambda request:requests.append(request.url))
                ctx.route(base+"norcet/mock-tests/mock-100/",lambda route:route.fulfill(content_type="text/html",body=shell("")))
                ctx.route(base+"norcet/mock-tests/mock-100/result/",lambda route:route.fulfill(content_type="text/html",body=shell("result")))
                ctx.route("**/study-metrics.json",lambda route:route.fulfill(json=raw))
                ctx.route("**/master-json-data/"+digest+".json",lambda route:route.fulfill(content_type="application/json",body=payload))
                page.goto(base+"norcet/mock-tests/mock-100/",wait_until="domcontentloaded")
                card=page.locator('[data-paper="'+path+'"]')
                expect(card).to_be_visible(timeout=30000)
                assert not any("/master-json-data/" in u for u in requests)
                before=page.evaluate("()=>Object.keys(localStorage).filter(k=>k.startsWith('nursing-master-series-v1:'))")
                assert before==[]
                card.get_by_role("button",name="Start Strict Simulation",exact=True).click()
                consent(page,"Strict exam simulation")
                expect(page.locator("#master-question-heading")).to_have_text(questions[0]["stem"])
                expect(page.locator("#exam .palette button")).to_have_count(40)
                page.locator('input[name=answer][value=A]').check()
                page.get_by_role("button",name="Next Question",exact=True).click()
                page.locator('input[name=answer][value=A]').check()
                active="nursing-master-series-v1:active:"+path
                history="nursing-master-series-v1:history:"+path
                saved=page.evaluate("k=>JSON.parse(localStorage.getItem(k))",active)
                assert saved["signature"]==record["signature"] and saved["answers"]=={questions[0]["id"]:"A",questions[1]["id"]:"A"}
                page.get_by_role("button",name="Save and Leave",exact=True).click()
                expect(card.get_by_role("button",name="Resume timed attempt")).to_be_visible(timeout=30000)
                # Synthetic isolated clock boundary; existing wall-clock engine must lock section 1.
                page.evaluate("k=>{let a=JSON.parse(localStorage.getItem(k));a.lastSeen=a.start+45*60000+1000;localStorage.setItem(k,JSON.stringify(a))}",active)
                page.reload(wait_until="domcontentloaded")
                card.get_by_role("button",name="Resume timed attempt").click()
                expect(page.locator("#exam .exam-header strong")).to_have_text("Section 2 of 4",timeout=30000)
                expect(page.locator("#master-question-heading")).to_have_text(questions[40]["stem"])
                expect(page.get_by_role("button",name="Previous Question",exact=True)).to_be_disabled()
                assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)).id",active)==saved["id"]
                finish(page)
                expect(page.locator("#results")).to_contain_text("Score: 0.67 / 160")
                result=page.evaluate("k=>JSON.parse(localStorage.getItem(k))[0]",history)
                assert result["id"]==saved["id"] and result["outcome"]["correct"]==1 and result["outcome"]["wrong"]==1 and result["outcome"]["skipped"]==158 and result["outcome"]["total"]==160
                assert len(result["subjects"])==35
                q1=page.locator('.answer-review-card[data-question="1"]')
                q1.locator("summary").click()
                expect(q1.locator(".rationale-option")).to_have_count(4)
                expect(q1.locator(".result-references a")).to_have_attribute("href","https://www.who.int/")
                share=page.locator(".result-share-card")
                before=page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")
                share.get_by_role("button",name="Share result",exact=True).click()
                preview=share.locator(".result-share-preview")
                expect(preview).to_be_visible(timeout=10000)
                assert preview.evaluate("async img=>{await img.decode();return img.naturalWidth===1080&&img.naturalHeight===1350&&img.src.startsWith('blob:')}")
                with page.expect_download() as dl:
                    share.get_by_role("link",name="Download PNG",exact=True).click()
                png=dl.value.path().read_bytes()
                assert png[:8]==bytes.fromhex("89504e470d0a1a0a")
                assert page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")==before
                page.get_by_role("button",name="Back to Mock Series").click()
                expect(card).to_be_visible(timeout=30000)
                card.get_by_role("button",name="Open Mock Test",exact=True).click()
                consent(page,"Flexible practice")
                expect(page.locator("main h1")).to_have_text("Flexible practice")
                page.get_by_role("button",name="Next Section",exact=True).click()
                expect(page.locator("#master-question-heading")).to_have_text(questions[40]["stem"])
                page.locator('input[name=answer][value=A]').check()
                flex="nursing-master-series-v1:flex:active:"+path
                assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)).answers",flex)=={questions[40]["id"]:"A"}
                page.get_by_role("button",name="Pause Timer",exact=True).click()
                expect(page.get_by_role("heading",name="Practice paused",exact=True)).to_be_visible()
                assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)).pausedAt!==undefined",flex)
                assert page.evaluate("k=>JSON.parse(localStorage.getItem(k))[0].id",history)==saved["id"]
                assert not any("/source-cache/Mock-Tests/" in url for url in requests)
                no_overflow(page)
        # A named special record accidentally present in metrics cannot appear or
        # start in this held adapter, including a directly requested native URL.
        # The full active synthetic special start/resume/expiry test is a later
        # composition requirement with the independently reviewed event scheduler.
        special="norcet-mains-new-year-2027-special"
        special_path="Mock-Tests/"+special+"-v1.json"
        special_record={**record,"paperId":special,"number":None,"path":special_path,"title":"New Year Special"}
        held_metrics={**raw,"masterSeries":{**raw["masterSeries"],"records":[*released,special_record]}}
        with browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True) as ctx:
            page=ctx.new_page()
            requests=[]
            page.on("request",lambda request:requests.append(request.url))
            ctx.route(base+"norcet/mock-tests/"+special+"/",lambda route:route.fulfill(content_type="text/html",body=shell("").replace("mock-100",special)))
            ctx.route("**/study-metrics.json",lambda route:route.fulfill(json=held_metrics))
            ctx.route(re.compile(r".*/practice-schedule\.js(?:\?.*)?$"),lambda route:route.fulfill(content_type="application/javascript",body=held_calendar))
            page.goto(base+"norcet/mock-tests/",wait_until="domcontentloaded")
            expect(page.locator("#catalog")).to_be_visible(timeout=30000)
            expect(page.locator('[data-paper="'+special_path+'"]')).to_have_count(0)
            page.goto(base+"norcet/mock-tests/"+special+"/",wait_until="domcontentloaded")
            expect(page.locator("#catalog")).to_be_visible(timeout=30000)
            expect(page.locator('[data-paper="'+special_path+'"]')).to_have_count(0)
            expect(page.locator("#status")).to_contain_text("not available")
            assert not any("/master-json-data/" in url for url in requests)
            assert not page.evaluate("()=>Object.keys(localStorage).some(k=>k.startsWith('nursing-master-series-v1:'))")
        browser.close()
finally:
    server.shutdown()
    server.server_close()
print("Typed JSON native detail, strict section lock/resume/score, exact A-D rationales, local PNG, flexible pause, and storage isolation at desktop/mobile passed.",flush=True)
