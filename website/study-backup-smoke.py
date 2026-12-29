"""Real-browser origin transfer regression: synthetic records only, no live websites."""
import json
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright, expect

site = Path(__file__).resolve().parent
servers = [ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(site))) for _ in range(2)]
for server in servers:
    Thread(target=server.serve_forever, daemon=True).start()
urls = [f"http://127.0.0.1:{s.server_port}/study-backup.html" for s in servers]
seed = """() => {
  const day='2026-12-29',p='Chapters/Nursing-Foundations/MCQs/Bank.md',m='Mock-Tests/Archive.md';
  const D=window.SarkariPeSSCData,profile=D.profiles[0],now=Date.now();
  const q=Array.from({length:profile.questions},(_,i)=>({id:'ssc:fixture-'+i,text:'Synthetic '+i,options:['a','b','c','d'],answer:0,rationale:'Synthetic explanation',source:{kind:'original',reference:'Synthetic test'},chapterId:'arithmetic',topicId:'number-system'}));
  const a={schema:1,family:'ssc',id:'ssc-ui-fixture',mockId:'example',profileId:profile.id,mockVersion:1,mode:'flexible',profileSnapshot:JSON.parse(JSON.stringify(profile)),startedAt:now,questionOrder:q,answers:{},marked:[],answerDays:{},lastAnswerDay:{},completedAt:null,result:null,elapsedMs:0,activeSince:now,activeBaseMs:0,pausedAt:null};
  D.choose(a,0,0,now);D.pause(a,now+1000);D.save(localStorage,a);
  localStorage.setItem('nursing-marks-v1',JSON.stringify([{path:p,stem:'Source mark'}]));
  localStorage.setItem('nursing-study-streak-day-v1:'+day,'1');
  localStorage.setItem('nursing-study-answer-v1:'+JSON.stringify([day,p,'abc-3']),JSON.stringify({day,path:p,fingerprint:'abc-3',at:now,attemptId:'fixture',outcome:'correct'}));
  localStorage.setItem('nursing-master-series-v1:flex:active:'+m,JSON.stringify({id:'flex-fixture',signature:'archive-v1',mode:'flexible',start:now,lastSeen:now+1000,pausedAt:now+1000,pausedMs:0,answers:{},marked:{}}));
  localStorage.setItem('sarkaripe-exam:ssc:practice:v1',JSON.stringify([{id:'ssc:practice-fixture',day,answer:0,correct:true,chapterId:'arithmetic',topicId:'number-system'}]));
  localStorage.setItem('sarkaripe-theme-preset-v1','mint');
  localStorage.setItem('nursing-theme','light');
  localStorage.setItem('sarkaripe-exam-v1','ssc');
  localStorage.setItem('foreign-auth-token','DO_NOT_EXPORT');
  sessionStorage.setItem('nursing-weekly-shared-private-token-v1','DO_NOT_EXPORT');
  return Object.fromEntries(Object.entries(localStorage));
}"""
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        for width,height in [(1440,900),(390,844),(320,740)]:
            context=browser.new_context(viewport={"width":width,"height":height},is_mobile=width<700,has_touch=width<700,accept_downloads=True)
            # All tests use both actual HTTP origins in the SAME browser context.
            # Neither production domain nor any learner's real data are touched.
            bad_requests=[]
            context.on("request",lambda r:bad_requests.append(r.url) if r.method!="GET" or not any(r.url.startswith(u.rsplit("/",1)[0]+"/") for u in urls) else None)
            src=context.new_page();src.goto(urls[0]);src.wait_for_function("typeof StudyBackup!=='undefined'&&!!window.SarkariPeSSCData")
            before=src.evaluate(seed)
            dst=context.new_page();dst.goto(urls[1]);dst.wait_for_function("typeof StudyBackup!=='undefined'&&!!window.SarkariPeSSCData")
            assert dst.evaluate("localStorage.length")==0
            dst.evaluate("""()=>{localStorage.setItem('nursing-theme','dark');localStorage.setItem('nursing-marks-v1',JSON.stringify([{path:'Chapters/Nursing-Foundations/MCQs/Bank.md',stem:'Destination mark'}]))}""")
            dest_before=dst.evaluate("Object.fromEntries(Object.entries(localStorage))")
            with src.expect_download() as download:
                src.get_by_role("button",name="Download study backup").click()
            file=download.value.path()
            payload=json.loads(Path(file).read_text(encoding="utf-8"))
            assert payload["version"]==2 and payload["origin"]==urls[0].rsplit("/",1)[0]
            assert "DO_NOT_EXPORT" not in json.dumps(payload)
            assert payload["omitted"]==0
            exported={r["key"]:r["value"] for r in payload["entries"]}
            assert exported=={k:v for k,v in before.items() if k!="foreign-auth-token"}
            # Malicious file is rejected before preview; no local storage mutation.
            hostile=dict(payload,entries=[{"key":"sarkaripe-exam:ssc:access-token","value":"not allowed"}])
            dst.locator("#backup-file").set_input_files({"name":"hostile.json","mimeType":"application/json","buffer":json.dumps(hostile).encode()})
            expect(dst.locator("#backup-status")).to_contain_text("Invalid or unsupported")
            expect(dst.locator("#backup-preview")).to_be_hidden()
            assert dst.evaluate("Object.fromEntries(Object.entries(localStorage))")==dest_before
            dst.locator("#backup-file").set_input_files(file)
            expect(dst.locator("#backup-preview")).to_be_visible()
            expect(dst.locator("#backup-status")).to_contain_text("Preview only")
            expect(dst.locator("#backup-conflicts")).to_be_visible()
            assert dst.evaluate("Object.fromEntries(Object.entries(localStorage))")==dest_before
            dst.get_by_role("button",name="Import compatible records").click()
            expect(dst.locator("#backup-status")).to_contain_text("compatible records imported")
            result=dst.evaluate("Object.fromEntries(Object.entries(localStorage))")
            for k,v in exported.items():
                if k not in {"nursing-theme","nursing-marks-v1","sarkaripe-theme-preset-v1"}:
                    assert result[k]==v,k
            assert result["nursing-theme"]=="dark"
            assert "sarkaripe-theme-preset-v1" not in result
            assert len(json.loads(result["nursing-marks-v1"]))==2
            assert dst.evaluate("SarkariPeSSCData.historyStatus(localStorage).valid")==1
            assert src.evaluate("Object.fromEntries(Object.entries(localStorage))")==before
            assert dst.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
            assert not bad_requests,bad_requests
            context.close()
        browser.close()
    print("Study backup v2: old/new isolated origins, desktop and 390/320 mobile, consent, history, no uploads, exact source preserved.")
finally:
    for server in servers:
        server.shutdown()
        server.server_close()
