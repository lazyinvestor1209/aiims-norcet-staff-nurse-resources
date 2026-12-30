"""Controlled before/after master mock benchmark. Local synthetic sessions only."""
from pathlib import Path
from threading import Thread
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit
import hashlib,json,os,statistics
from playwright.sync_api import sync_playwright,expect

SITE=Path(__file__).resolve().parent
ROOT=SITE.parent
OUT=Path(os.environ.get("MASTER_PERF_OUTPUT","/tmp/master-performance"))
OUT.mkdir(parents=True,exist_ok=True)
COMPARE=os.environ.get("MASTER_PERF_COMPARE")=="1"
BASE_SHA="513cc41c4e90402ffbc7cd2f86e4967b7b425109"
BASE_BLOB="fc1915e34b27ee6a91912616b39e7357d1471bda"
BASELINE=(ROOT/"deployment/test-fixtures/master-series-before-stable-frame-513cc41.js").read_bytes()
assert hashlib.sha1(f"blob {len(BASELINE)}\0".encode()+BASELINE).hexdigest()==BASE_BLOB,"Pinned baseline fixture must match the exact reviewed Git blob"
assert b"exam.replaceChildren();const header" in BASELINE,"Expected pre-stable-frame baseline"
FULL=json.loads((SITE/"study-metrics.json").read_text())
SHARD=json.loads((SITE/"master-series-catalog.json").read_text())
assert SHARD=={k:FULL[k] for k in ("schema","sourceCommit","generatedAt","masterSeries")}
assert (SITE/"master-series-catalog.json").stat().st_size<(SITE/"study-metrics.json").stat().st_size//5
SERIES=SHARD["masterSeries"]
RECORD=next(r for r in SERIES["records"] if r["profile"]=="norcet-mains-practice" and r["scoreable"]==160 and SERIES["profiles"][r["profile"]]["sectionQuestions"]==40 and SERIES["profiles"][r["profile"]]["sections"]==4)
CARD_SELECTOR="#catalog [data-paper="+json.dumps(RECORD["path"])+"]"

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,variant,**kwargs):
        self.variant=variant
        super().__init__(*args,directory=str(SITE),**kwargs)
    def log_message(self,*args):pass
    def end_headers(self):
        path=urlsplit(self.path).path
        self.send_header("Cache-Control","public,max-age=3600" if path.endswith((".js",".css",".svg")) else "no-cache")
        super().end_headers()
    def do_GET(self):
        if self.variant=="baseline" and urlsplit(self.path).path=="/master-series.js":
            self.send_response(200);self.send_header("Content-Type","application/javascript");self.send_header("Content-Length",str(len(BASELINE)));self.end_headers();self.wfile.write(BASELINE);return
        super().do_GET()

def server_for(variant):
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,variant=variant))
    Thread(target=server.serve_forever,daemon=True).start()
    return server,"http://127.0.0.1:"+str(server.server_address[1])+"/"

def start_mock(page,mode):
    page.locator(CARD_SELECTOR).get_by_role("button",name="Start Strict Simulation" if mode=="strict" else "Open Mock Test",exact=True).click()
    dialog=page.locator("dialog.exam-instructions[open]")
    expect(dialog).to_be_visible()
    dialog.get_by_role("button",name="Next",exact=True).click()
    dialog.locator('input[name=exam-instructions-mode][value="'+mode+'"]').check()
    dialog.get_by_role("checkbox",name="I have read and understood the instructions.").check()
    dialog.get_by_role("button",name="I am ready to begin",exact=True).click()
    expect(page.locator("#exam .question")).to_be_visible(timeout=30000)
    expect(page.locator("#exam .palette button")).to_have_count(40)

def catalog_timing(page,url,first):
    if first:page.goto(url,wait_until="domcontentloaded")
    else:page.reload(wait_until="domcontentloaded")
    expect(page.locator(CARD_SELECTOR)).to_be_visible(timeout=30000)
    return page.evaluate("""()=>({readyMs:Math.round(performance.now()),navigation:performance.getEntriesByType('navigation').map(e=>({ttfb:Math.round(e.responseStart),dom:Math.round(e.domContentLoadedEventEnd)}))[0],resources:performance.getEntriesByType('resource').map(e=>({path:new URL(e.name).pathname,transfer:e.transferSize,decoded:e.decodedBodySize,ms:Math.round(e.duration)})),longTasks:window.__masterLongTasks||[]})""")

PROBE="""() => {
 const exam=document.querySelector('#exam'),selectors={header:'.exam-header',sidebar:'.exam-palette-sidebar',ring:'#section-ring',guest:'.exam-guest',palette:'.palette',controls:'.exam-focus-controls'};
 const refs=Object.fromEntries(Object.entries(selectors).map(([key,selector])=>[key,exam.querySelector(selector)]));
 const rec=window.__masterProbe={before:exam.querySelector('.question>p').textContent,frames:[],mutations:0,started:0,done:false};
 const observer=new MutationObserver(rows=>{rec.mutations+=rows.reduce((sum,row)=>sum+row.addedNodes.length+row.removedNodes.length,0)});
 observer.observe(exam,{childList:true,subtree:true});
 document.addEventListener('click',function begin(e){
   const button=e.target.closest('button');if(!button||button.textContent!=='Next Question')return;
   document.removeEventListener('click',begin,true);rec.started=performance.now();
   const visible=n=>!!n&&n.isConnected&&n.getBoundingClientRect().width>0&&n.getBoundingClientRect().height>0&&getComputedStyle(n).visibility==='visible'&&!n.closest('[hidden]');
   const sample=()=>{const q=exam.querySelector('.question');rec.frames.push({ms:Math.round(performance.now()-rec.started),question:q?.querySelector('p')?.textContent||'',header:visible(exam.querySelector('.exam-header')),sidebar:visible(exam.querySelector('.exam-palette-sidebar')),questionVisible:visible(q)});
     if(rec.frames.length<5)requestAnimationFrame(sample);else{observer.disconnect();rec.identity=Object.fromEntries(Object.entries(refs).map(([key,value])=>[key,!!value&&value===exam.querySelector(selectors[key])]));rec.done=true;}
   };requestAnimationFrame(sample);
 },true);
}"""

def exercise(page,variant,width,mode):
    start_mock(page,mode)
    exam=page.locator("#exam")
    expect(exam.locator(".exam-guest")).to_be_visible()
    expect(exam.locator("video:visible")).to_have_count(0)
    page.screenshot(path=str(OUT/f"{variant}-{width}-{mode}-before.png"))
    rows=[]
    for step in range(3):
        before=exam.locator(".question>p").first.inner_text()
        page.evaluate(PROBE)
        exam.get_by_role("button",name="Next Question",exact=True).click()
        page.wait_for_function("window.__masterProbe?.done===true",timeout=10000)
        result=page.evaluate("window.__masterProbe")
        assert result["before"]==before and all(frame["question"]!=before for frame in result["frames"]),result
        if variant=="candidate":
            assert all(frame["header"] and frame["sidebar"] and frame["questionVisible"] for frame in result["frames"]),result
            assert all(result["identity"].values()),result
        rows.append(result)
    page.screenshot(path=str(OUT/f"{variant}-{width}-{mode}-after.png"))
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
    expect(exam.locator(".palette button[aria-current=true]")).to_have_text("4")
    exam.locator('input[name=answer][value="A"]').check()
    exam.get_by_role("button",name="Mark for Review",exact=True).click()
    expect(exam.locator(".palette button[aria-current=true]")).to_have_attribute("data-state","review")
    if mode=="flexible":
        page.evaluate("()=>{window.__stableHeader=document.querySelector('#exam .exam-header');window.__stableGuest=document.querySelector('#exam .exam-guest')}")
        exam.get_by_role("button",name="Next Section",exact=True).click()
        expect(exam.locator(".question>p").first).to_have_text("Question 41 of 160")
        if variant=="candidate":assert page.evaluate("window.__stableHeader===document.querySelector('#exam .exam-header')&&window.__stableGuest===document.querySelector('#exam .exam-guest')")
        exam.get_by_role("button",name="Pause Timer",exact=True).click()
        expect(exam.get_by_text("Practice paused",exact=True)).to_be_visible()
        expect(exam.locator(".question")).to_have_count(0)
        exam.get_by_role("button",name="Resume Timer",exact=True).click()
        expect(exam.locator(".question>p").first).to_have_text("Question 41 of 160")
    exam.get_by_role("button",name="Save and Leave",exact=True).click()
    expect(page.locator("#catalog")).to_be_visible()
    return rows

results=[]
servers=[]
try:
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for variant in (("baseline","candidate") if COMPARE else ("candidate",)):
            server,base=server_for(variant);servers.append(server)
            for width in (320,390,1440):
                context=browser.new_context(viewport={"width":width,"height":900},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce")
                page=context.new_page()
                page.add_init_script("""window.__masterLongTasks=[];try{new PerformanceObserver(l=>window.__masterLongTasks.push(...l.getEntries().map(e=>Math.round(e.duration)))).observe({type:'longtask',buffered:true})}catch{}""")
                url=base+"master-series.html"
                cold=catalog_timing(page,url,True);warm=catalog_timing(page,url,False)
                expected="/master-series-catalog.json" if variant=="candidate" else "/study-metrics.json"
                for timing in (cold,warm):
                    assert any(e["path"]==expected for e in timing["resources"]),timing
                    if variant=="candidate":assert not any(e["path"]=="/study-metrics.json" for e in timing["resources"]),timing
                page.screenshot(path=str(OUT/f"{variant}-{width}-catalog.png"))
                strict=exercise(page,variant,width,"strict")
                flexible=exercise(page,variant,width,"flexible")
                result={"variant":variant,"width":width,"cold":cold,"warm":warm,"strict":strict,"flexible":flexible};results.append(result)
                print("MASTER PERF",json.dumps({"variant":variant,"width":width,"coldMs":cold["readyMs"],"warmMs":warm["readyMs"],"data":next(e for e in cold["resources"] if e["path"]==expected),"strictFirstFrameMedianMs":statistics.median(r["frames"][0]["ms"] for r in strict),"flexFirstFrameMedianMs":statistics.median(r["frames"][0]["ms"] for r in flexible),"strictMutationMedian":statistics.median(r["mutations"] for r in strict),"flexMutationMedian":statistics.median(r["mutations"] for r in flexible)}),flush=True)
                context.close()
            if variant=="candidate":
                context=browser.new_context();page=context.new_page()
                page.route("**/master-series-catalog.json",lambda route:route.fulfill(status=404,body="not found"))
                page.goto(base+"master-series.html")
                expect(page.locator(CARD_SELECTOR)).to_be_visible(timeout=30000);context.close()
                context=browser.new_context();page=context.new_page()
                page.route("**/master-series-catalog.json",lambda route:route.fulfill(json={"schema":1,"masterSeries":{}}))
                page.goto(base+"master-series.html")
                expect(page.locator("#status")).to_contain_text("Mock catalog unavailable")
                expect(page.locator("#catalog [data-paper]")).to_have_count(0);context.close()
        browser.close()
finally:
    for server in servers:server.shutdown();server.server_close()
    (OUT/"master-benchmark.json").write_text(json.dumps({"baselineCommit":BASE_SHA if COMPARE else None,"baselineBlob":BASE_BLOB if COMPARE else None,"candidateCommit":FULL["sourceCommit"],"record":RECORD["path"],"runs":results},indent=2))
print("Master performance: exact shard and real stable-frame assertions passed. Lab observations, not field INP.")
