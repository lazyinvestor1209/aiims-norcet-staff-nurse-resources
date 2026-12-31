"""Browser-cache and tab-readiness proof on the same packaged bytes, locally only."""
from collections import Counter
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock, Thread
from urllib.parse import urlsplit
import re
import json
import time
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parent / "public"
FP = re.compile(r"\./_static/([0-9a-f]{64})/([a-z0-9-]+\.(?:js|css))")
RTT = .12

class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_):
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        with self.server.guard:
            self.server.hits[path] += 1
        if path.endswith((".js",".css")):
            time.sleep(RTT)
        # Baseline serves exactly the candidate HTML except replacing hashes
        # with original, revalidating aliases of the exact same bytes.
        entries={"/":"index.html","/index.html":"index.html","/exams.html":"exams.html",
                 "/master-series.html":"master-series.html","/ssc/":"ssc/index.html","/nursing/":"nursing/index.html",
                 "/norcet/mock-tests/":"norcet/mock-tests/index.html",
                 "/nursing-progress/":"nursing-progress/index.html","/ssc-progress/":"ssc-progress/index.html"}
        if self.server.baseline and path in entries:
            file = ROOT / entries[path]
            data = FP.sub(lambda m:"./"+m[2]+"?v=baseline-"+m[1],file.read_text(encoding="utf-8")).encode()
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        super().do_GET()

    def end_headers(self):
        path=urlsplit(self.path).path
        if not self.server.baseline and re.fullmatch(r"/_static/[0-9a-f]{64}/[a-z0-9-]+\.(?:js|css)",path) and (ROOT/path.lstrip("/")).is_file():
            self.send_header("Cache-Control","public,max-age=31536000,immutable")
        else:
            self.send_header("Cache-Control","public,max-age=0,must-revalidate")
        super().end_headers()

def snapshot(server):
    with server.guard:
        return Counter(server.hits)

def ready(page, selector):
    expect(page.locator(selector).first).to_be_visible(timeout=30000)
    expect(page.locator("html")).not_to_have_attribute("data-workspace-boot","pending")
    if selector=="#progress-filter-toggle":
        expect(page.locator("#progress-filter")).to_be_enabled(timeout=30000)
        expect(page.locator("#progress-list")).to_have_attribute("aria-busy","false")
        expected=len(json.loads((ROOT/"study-metrics.json").read_text())["chapters"])
        expect(page.locator(".progress-chapter-entry")).to_have_count(expected)
        expect(page.locator(".progress-chapter-entry").first).to_be_visible()
    if selector=="#progress-page.ssc-workspace .ssc-progress-overview":
        expected=sum(bool(c.get("practiceIds")) for c in json.loads((ROOT/"ssc-data/v2/manifest.json").read_text())["chapters"])
        expect(page.locator(".progress-chapter-entry")).to_have_count(expected)
        expect(page.locator(".progress-chapter-entry").first).to_be_visible()
    page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")

def traffic(page, server, step_name, click, selector):
    before=snapshot(server)
    started=time.monotonic()
    click()
    ready(page,selector)
    elapsed=(time.monotonic()-started)*1000
    hit=snapshot(server)-before
    # Browser routing is deliberately not used: Playwright routing disables HTTP cache.
    sent={k:v for k,v in hit.items() if k.startswith("/_static/") or (k.endswith((".js",".css")) and "/" not in k[1:])}
    timings=page.evaluate("""()=>({dcl:performance.getEntriesByType('navigation')[0]?.domContentLoadedEventEnd,
       fcp:performance.getEntriesByName('first-contentful-paint')[0]?.startTime,
       hashed:performance.getEntriesByType('resource').filter(r=>new URL(r.name).pathname.startsWith('/_static/')).map(r=>({size:r.transferSize,path:new URL(r.name).pathname}))})""")
    print(f"{step_name}: clicked-to-usable {elapsed:.0f}ms, DCL {timings['dcl']}, FCP {timings['fcp']}, root static network requests {sum(sent.values())}",flush=True)
    return sent,timings,elapsed

def check(browser,width,baseline):
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=ROOT))
    server.baseline=baseline
    server.guard=Lock()
    server.hits=Counter()
    Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}/"
    context=browser.new_context(viewport={"width":width,"height":844 if width<600 else 900},
                                is_mobile=width<600,has_touch=width<600,reduced_motion="reduce",
                                # Loopback bypass, all external requests egress to a closed local proxy.
                                proxy={"server":"http://127.0.0.1:9","bypass":"127.0.0.1"})
    results=[]
    try:
        page=context.new_page()
        label=f"{'raw' if baseline else 'fingerprinted'} {width}px"
        initial=traffic(page,server,label+" Nursing Library cold",
                        lambda: page.goto(base+"?exam=nursing&library=1",wait_until="domcontentloaded"),"#chapters .chapter")
        assert initial[0], "Cold start must fetch assets"
        state=page.evaluate("""()=>{const seed={'nursing-routine-v1':JSON.stringify(emptyRoutine()),
          'nursing-completion-v1':'{}','sarkaripe-exam:ssc:attempts:v1':'[]','sarkaripe-exam:ssc:practice:v1':'[]'};
          for(const [k,v] of Object.entries(seed))localStorage.setItem(k,v);return seed}""")
        def nav(title):
            return lambda:page.locator(f'.studio-nav a[title="{title}"]').click()
        for title,selector,query in [("My Progress","#progress-filter-toggle","progress=1"),("Metrics","#metrics-totals","metrics=1"),("Library","#chapters .chapter","library=1")]:
            hit,timing,ms=traffic(page,server,label+" Nursing "+title,nav(title),selector)
            if title in ("Library","My Progress"):
                destination=urlsplit(page.url)
                assert destination.path==("/nursing/" if title=="Library" else "/nursing-progress/") and not destination.query and not destination.fragment, page.url
            else:
                assert query in page.url and "exam=ssc" not in page.url
            if baseline:
                # Unfingerprinted root scripts/styles must actually revalidate.
                assert "/studio.js" in hit and "/styles.css" in hit,hit
                assert not any(k.startswith("/_static/") for k in hit) and not timing["hashed"],timing
            else:
                assert not any(k.startswith("/_static/") for k in hit),hit
                assert timing["hashed"] and all(r["size"]==0 for r in timing["hashed"]),timing
            results.append(ms)
        # Nursing mock catalog has its own entry. Shared styles and scripts
        # must be reused, and returning to the warm Library must not refetch them.
        hit,timing,ms=traffic(page,server,label+" Nursing Mock series",nav("Mock series"),"#catalog .series-overview")
        if not baseline:
            assert any(r["path"].endswith("/studio.css") and r["size"]==0 for r in timing["hashed"]),timing
            assert not any(k.endswith("/studio.css") for k in hit),hit
        hit,timing,ms=traffic(page,server,label+" Nursing Library return",nav("Library"),"#chapters .chapter")
        destination=urlsplit(page.url)
        assert destination.path=="/nursing/" and not destination.query and not destination.fragment, page.url
        if not baseline:
            assert not any(k.startswith("/_static/") for k in hit),hit
        # Same origin, genuinely changed family: only never-before-loaded hashed
        # assets can go to network. Shared CSS/registry/theme must reuse cache.
        hit,timing,ms=traffic(page,server,label+" SSC Home",
                              lambda:page.get_by_role("combobox",name="Switch exam").select_option("ssc"),"#home.ssc-workspace")
        assert urlsplit(page.url).path == "/ssc/" and not urlsplit(page.url).query
        if not baseline:
            assert any(r["path"].endswith("/studio.css") and r["size"]==0 for r in timing["hashed"]),timing
            assert not any(k.endswith("/studio.css") for k in hit),hit
        for title,selector,query in [("Library","#library.ssc-workspace .chapter","library=1"),("My Progress","#progress-page.ssc-workspace .ssc-progress-overview","progress=1")]:
            hit,timing,ms=traffic(page,server,label+" SSC "+title,nav(title),selector)
            if title=="My Progress":
                destination=urlsplit(page.url)
                assert destination.path=="/ssc-progress/" and not destination.query and not destination.fragment, page.url
            else:
                assert query in page.url and "exam=ssc" in page.url
            if baseline:
                assert "/exam-workspace.js" in hit and "/styles.css" in hit,hit
                assert not any(k.startswith("/_static/") for k in hit) and not timing["hashed"],timing
            else:
                assert not any(k.startswith("/_static/") for k in hit),hit
                assert timing["hashed"] and all(r["size"]==0 for r in timing["hashed"]),timing
            results.append(ms)
        page.go_back(wait_until="domcontentloaded")
        ready(page,"#library.ssc-workspace .chapter")
        assert "exam=ssc" in page.url and "library=1" in page.url
        page.go_forward(wait_until="domcontentloaded")
        ready(page,"#progress-page.ssc-workspace .ssc-progress-overview")
        assert urlsplit(page.url).path=="/ssc-progress/" and not urlsplit(page.url).query and not urlsplit(page.url).fragment
        assert page.evaluate("keys=>Object.fromEntries(keys.map(k=>[k,localStorage.getItem(k)]))",list(state))==state
        return results
    finally:
        context.close()
        server.shutdown()
        server.server_close()

def main():
    assert (ROOT/"_static").is_dir()
    headers=(ROOT/"_headers").read_text()
    assert "/_static/*\n  Cache-Control: public, max-age=31536000, immutable\n" in headers
    assert headers.count("immutable")==1
    with sync_playwright() as p:
        browser=p.chromium.launch()
        try:
            for width in (1440,390):
                raw=check(browser,width,True)
                hashed=check(browser,width,False)
                # Exact network assertions are the deterministic acceptance gate.
                # Timing is reported, not made into a flaky wall-clock threshold.
                print(f"{width}px median warm click-to-usable: {sorted(raw)[len(raw)//2]:.0f}ms raw vs {sorted(hashed)[len(hashed)//2]:.0f}ms fingerprinted under {RTT*1000:.0f}ms/request artificial delay",flush=True)
        finally:
            browser.close()

if __name__=="__main__":
    main()
