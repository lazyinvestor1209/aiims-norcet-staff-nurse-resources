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
seed = """async () => {
  const day='2026-12-29',p='Chapters/Nursing-Foundations/MCQs/Bank.md',m='Mock-Tests/Archive.md';
  const D=window.SarkariPeSSCData,profile=D.profiles[0],now=Date.now();
  const metrics=await (await fetch('./study-metrics.json')).json(),published=metrics.masterSeries.records.find(r=>r.profile==='norcet-mains-practice');
  const q=Array.from({length:profile.questions},(_,i)=>({id:'ssc:fixture-'+i,text:'Synthetic '+i,options:['a','b','c','d'],answer:0,rationale:'Synthetic explanation',source:{kind:'original',reference:'Synthetic test'},chapterId:'arithmetic',topicId:'number-system'}));
  const a={schema:1,family:'ssc',id:'ssc-ui-fixture',mockId:'example',profileId:profile.id,mockVersion:1,mode:'flexible',profileSnapshot:JSON.parse(JSON.stringify(profile)),startedAt:now,questionOrder:q,answers:{},marked:[],answerDays:{},lastAnswerDay:{},completedAt:null,result:null,elapsedMs:0,activeSince:now,activeBaseMs:0,pausedAt:null};
  D.choose(a,0,0,now);D.pause(a,now+1000);D.save(localStorage,a);
  const completed={...JSON.parse(JSON.stringify(a)),id:'ssc-ui-result',mode:'strict',pausedAt:null,activeSince:now,activeBaseMs:0,completedAt:null,result:null};D.finish(completed,now+2000);D.save(localStorage,completed);
  const catalog=await (await fetch('./ssc-catalog.json')).json(),mts=catalog.mocks.find(m=>m.id==='mts-2025-cbe-mock-01');
  if(!mts)throw Error('Published MTS fixture is required for backup integration');
  const paused=D.makeAttempt(catalog,mts.id,now-60000,'flexible');
  D.choose(paused,0,paused.questionOrder[0].answer,now-59999);D.choose(paused,89,paused.questionOrder[89].answer,now-59998);D.pause(paused,now-59000);D.save(localStorage,paused);
  const start=now-45*60000-5000,done=D.makeAttempt(catalog,mts.id,start,'strict');
  D.choose(done,20,done.questionOrder[20].answer,start+1);D.choose(done,21,(done.questionOrder[21].answer+1)%4,start+2);
  D.choose(done,40,done.questionOrder[40].answer,start+45*60000);D.choose(done,41,(done.questionOrder[41].answer+1)%4,start+45*60000+1);D.finish(done,now-2000);D.save(localStorage,done);
  const cpo=catalog.mocks.find(m=>m.id==='cpo-2026-paper1-mock-01');
  if(!cpo)throw Error('Published CPO fixture is required for backup integration');
  const cpoPaused=D.makeAttempt(catalog,cpo.id,now-120000,'flexible');
  D.choose(cpoPaused,99,cpoPaused.questionOrder[99].answer,now-119999);D.pause(cpoPaused,now-119000);D.save(localStorage,cpoPaused);
  const cpoDone=D.makeAttempt(catalog,cpo.id,now-5000,'strict');
  D.choose(cpoDone,0,cpoDone.questionOrder[0].answer,now-4999);D.choose(cpoDone,1,(cpoDone.questionOrder[1].answer+1)%4,now-4998);D.finish(cpoDone,now-2000);D.save(localStorage,cpoDone);
  const R=window.JustMockAIRailwayData,rail=await (await fetch('./railway-catalog.json')).json(),railMock=rail.mocks[0];
  const rPaused=R.makeAttempt(rail,railMock.id,now-180000,'flexible','hi');
  R.choose(rPaused,99,rPaused.questionOrder[99].answer,now-179999);R.pause(rPaused,now-179000);R.save(localStorage,rPaused);
  const rDone=R.makeAttempt(rail,railMock.id,now-6000,'strict','en');
  R.choose(rDone,0,rDone.questionOrder[0].answer,now-5999);R.choose(rDone,99,(rDone.questionOrder[99].answer+1)%4,now-5998);R.finish(rDone,now-3000);R.save(localStorage,rDone);
  localStorage.setItem('nursing-master-series-v1:history:'+published.path,JSON.stringify([{id:'legacy-ui-summary',finishedAt:now,outcome:{score:1,total:published.scoreable,correct:1,wrong:0,skipped:published.scoreable-1}}]));
  localStorage.setItem('nursing-marks-v1',JSON.stringify([{path:p,stem:'Source mark'}]));
  localStorage.setItem('nursing-study-streak-day-v1:'+day,'1');
  localStorage.setItem('nursing-study-answer-v1:'+JSON.stringify([day,p,'abc-3']),JSON.stringify({day,path:p,fingerprint:'abc-3',at:now,attemptId:'fixture',outcome:'correct'}));
  localStorage.setItem('nursing-master-series-v1:flex:active:'+published.path,JSON.stringify({id:'flex-fixture',signature:published.signature,mode:'flexible',start:now,lastSeen:now+1000,pausedAt:now+1000,pausedMs:0,answers:{},marked:{},timing:{version:1,partial:false,questionMs:{},sectionMs:{}}}));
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
            src=context.new_page();src.goto(urls[0]);src.wait_for_function("typeof StudyBackup!=='undefined'&&!!window.SarkariPeSSCData&&!!window.JustMockAIRailwayData")
            before=src.evaluate(seed)
            dst=context.new_page();dst.goto(urls[1]);dst.wait_for_function("typeof StudyBackup!=='undefined'&&!!window.SarkariPeSSCData&&!!window.JustMockAIRailwayData")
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
            active_key=next(k for k in exported if k.startswith("nursing-master-series-v1:flex:active:"))
            damaged=json.loads(exported[active_key]);damaged["timing"]={"version":1,"questionMs":{}}
            malformed=dict(payload,entries=[{"key":active_key,"value":json.dumps(damaged)}])
            dst.locator("#backup-file").set_input_files({"name":"malformed-timing.json","mimeType":"application/json","buffer":json.dumps(malformed).encode()})
            expect(dst.locator("#backup-status")).to_contain_text("unsupported format")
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
            assert dst.evaluate("SarkariPeSSCData.historyStatus(localStorage).valid")==6
            mts_rows=[a for a in json.loads(exported["sarkaripe-exam:ssc:attempts:v1"]) if a["profileId"]=="mts-2025-cbe"]
            assert len(mts_rows)==2
            paused_mts=next(a for a in mts_rows if a["mode"]=="flexible")
            done_mts=next(a for a in mts_rows if a["mode"]=="strict")
            assert paused_mts["pausedAt"] is not None and paused_mts["elapsedMs"]==1000
            assert done_mts["result"]["score"]==2 and [r["score"] for r in done_mts["result"]["sections"]]==[0,3,2,0]
            railway_rows=json.loads(exported["justmockai-exam:railway:attempts:v1"])
            assert len(railway_rows)==2
            paused_rail=next(a for a in railway_rows if a["mode"]=="flexible")
            done_rail=next(a for a in railway_rows if a["mode"]=="strict")
            assert paused_rail["language"]=="hi" and paused_rail["elapsedMs"]==1000 and paused_rail["pausedAt"] is not None
            assert done_rail["result"]["scoreThirds"]==2 and done_rail["result"]["score"]==2/3
            assert dst.evaluate("JustMockAIRailwayData.historyStatus(localStorage).valid")==2
            cpo_rows=[a for a in json.loads(exported["sarkaripe-exam:ssc:attempts:v1"]) if a["profileId"]=="cpo-2026-paper1"]
            assert len(cpo_rows)==2
            paused_cpo=next(a for a in cpo_rows if a["mode"]=="flexible")
            done_cpo=next(a for a in cpo_rows if a["mode"]=="strict")
            assert paused_cpo["pausedAt"] is not None and paused_cpo["elapsedMs"]==1000
            assert done_cpo["result"]["score"]==.75 and done_cpo["profileSnapshot"]["penalty"]==.25 and done_cpo["profileSnapshot"]["mins"]==[15,15,15,15]
            # Re-import is idempotent; no duplicate or timestamp changes.
            dst.locator("#backup-file").set_input_files(file)
            expect(dst.locator("#backup-preview")).to_be_visible()
            expect(dst.get_by_role("button",name="Import compatible records")).to_be_disabled()
            assert dst.evaluate("Object.fromEntries(Object.entries(localStorage))")==result
            assert src.evaluate("Object.fromEntries(Object.entries(localStorage))")==before
            assert dst.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
            assert not bad_requests,bad_requests
            # Read back real consumer screens using synthetic restored snapshots;
            # no real student records and no answer submissions.
            if width==1440:
                origin=urls[1].rsplit("/",1)[0]
                dst.goto(origin+"/exams.html?exam=ssc&mocks=1&series=cgl-2026-tier1&mock=example&attempt=ssc-ui-fixture")
                expect(dst.locator(".ssc-mock-stem")).to_have_text("Synthetic 0",timeout=30000)
                expect(dst.get_by_role("button",name="Resume Timer")).to_be_visible()
                assert dst.evaluate("SarkariPeSSCData.load(localStorage).find(a=>a.id==='ssc-ui-fixture').answers['ssc:fixture-0']")==0
                dst.goto(origin+"/exams.html?exam=ssc&mocks=1&series=cgl-2026-tier1&mock=example&attempt=ssc-ui-result")
                expect(dst.locator("#ssc-mock-result")).to_have_attribute("data-right","1",timeout=30000)
                expect(dst.locator("#ssc-mock-result")).to_have_attribute("data-score","2")
                expect(dst.locator(".ssc-mock-review-card").first).to_contain_text("Synthetic 0")
                assert dst.evaluate("SarkariPeSSCData.load(localStorage).find(a=>a.id==='ssc-ui-result').result.score")==2
                mts_url=origin+"/exams.html?exam=ssc&mocks=1&series=mts-2025-cbe&mock=mts-2025-cbe-mock-01&attempt="
                dst.goto(mts_url+done_mts["id"])
                expect(dst.locator("#ssc-mock-result")).to_have_attribute("data-score","2",timeout=30000)
                expect(dst.locator("#ssc-mock-result")).to_contain_text("Session I · 3 / 120")
                expect(dst.locator("#ssc-mock-result")).to_contain_text("Session II · 2 / 150")
                assert dst.evaluate("id=>SarkariPeSSCData.load(localStorage).find(a=>a.id===id)",done_mts["id"])==done_mts
                dst.goto(mts_url+paused_mts["id"])
                expect(dst.get_by_role("button",name="Resume Timer")).to_be_visible(timeout=30000)
                assert dst.evaluate("id=>SarkariPeSSCData.load(localStorage).find(a=>a.id===id)",paused_mts["id"])==paused_mts
                dst.get_by_role("button",name="Resume Timer").click()
                expect(dst.get_by_role("button",name="Pause Timer")).to_be_visible(timeout=30000)
                resumed_mts=dst.evaluate("id=>SarkariPeSSCData.load(localStorage).find(a=>a.id===id)",paused_mts["id"])
                assert resumed_mts["pausedAt"] is None and resumed_mts["elapsedMs"]>=1000
                for field in ("startedAt","profileSnapshot","questionOrder","answers","answerDays","lastAnswerDay"):
                    assert resumed_mts[field]==paused_mts[field]
                cpo_url=origin+"/exams.html?exam=ssc&mocks=1&series=cpo-2026-paper1&mock=cpo-2026-paper1-mock-01&attempt="
                dst.goto(cpo_url+done_cpo["id"])
                expect(dst.locator("#ssc-mock-result")).to_have_attribute("data-score","0.75",timeout=30000)
                assert dst.evaluate("id=>SarkariPeSSCData.load(localStorage).find(a=>a.id===id)",done_cpo["id"])==done_cpo
                dst.goto(cpo_url+paused_cpo["id"])
                expect(dst.get_by_role("button",name="Resume Timer")).to_be_visible(timeout=30000)
                assert dst.evaluate("id=>SarkariPeSSCData.load(localStorage).find(a=>a.id===id)",paused_cpo["id"])==paused_cpo
                dst.get_by_role("button",name="Resume Timer").click()
                expect(dst.get_by_role("button",name="Pause Timer")).to_be_visible(timeout=30000)
                resumed_cpo=dst.evaluate("id=>SarkariPeSSCData.load(localStorage).find(a=>a.id===id)",paused_cpo["id"])
                assert resumed_cpo["pausedAt"] is None and resumed_cpo["elapsedMs"]>=1000
                for field in ("startedAt","profileSnapshot","questionOrder","answers","answerDays","lastAnswerDay"):
                    assert resumed_cpo[field]==paused_cpo[field]
                # A conflicting older source snapshot must not overwrite the resumed destination.
                dst.goto(urls[1])
                dst.wait_for_function("typeof StudyBackup!=='undefined'")
                conflict_before=dst.evaluate("Object.fromEntries(Object.entries(localStorage))")
                resumed_after_navigation=dst.evaluate("id=>SarkariPeSSCData.load(localStorage).find(a=>a.id===id)",resumed_mts["id"])
                cpo_after_navigation=dst.evaluate("id=>SarkariPeSSCData.load(localStorage).find(a=>a.id===id)",resumed_cpo["id"])
                dst.locator("#backup-file").set_input_files(file)
                expect(dst.locator("#backup-preview")).to_be_visible()
                expect(dst.locator("#backup-conflicts")).to_be_visible()
                assert dst.evaluate("Object.fromEntries(Object.entries(localStorage))")==conflict_before
                assert dst.evaluate("id=>SarkariPeSSCData.load(localStorage).find(a=>a.id===id)",resumed_mts["id"])==resumed_after_navigation
                assert dst.evaluate("id=>SarkariPeSSCData.load(localStorage).find(a=>a.id===id)",done_mts["id"])==done_mts
                assert dst.evaluate("id=>SarkariPeSSCData.load(localStorage).find(a=>a.id===id)",done_cpo["id"])==done_cpo
                assert dst.evaluate("id=>SarkariPeSSCData.load(localStorage).find(a=>a.id===id)",resumed_cpo["id"])==cpo_after_navigation
                rail_url=origin+"/railway/mock-tests/mock-01/?attempt="
                dst.goto(rail_url+done_rail["id"])
                expect(dst.locator(".ssc-mock-result")).to_be_visible(timeout=30000)
                expect(dst.locator(".ssc-mock-result")).to_have_attribute("data-right","1")
                assert dst.evaluate("id=>JustMockAIRailwayData.load(localStorage).find(a=>a.id===id).result",done_rail["id"])==done_rail["result"]
                dst.goto(rail_url+paused_rail["id"])
                expect(dst.locator(".ssc-mock-pause-note")).to_be_visible(timeout=30000)
                expect(dst.get_by_role("combobox",name="Question language")).to_have_value("hi")
                assert dst.evaluate("id=>JustMockAIRailwayData.load(localStorage).find(a=>a.id===id)",paused_rail["id"])==paused_rail
                dst.get_by_role("button",name="Resume Timer").click()
                expect(dst.locator(".ssc-mock-pause-note")).to_have_count(0)
                resumed_rail=dst.evaluate("id=>JustMockAIRailwayData.load(localStorage).find(a=>a.id===id)",paused_rail["id"])
                assert resumed_rail["pausedAt"] is None and resumed_rail["elapsedMs"]>=1000 and resumed_rail["answers"]==paused_rail["answers"]
                dst.goto(origin+"/master-series.html")
                saved_paper=next(k.split(":history:",1)[1] for k in exported if k.startswith("nursing-master-series-v1:history:"))
                card=dst.locator(".card[data-paper]").filter(has=dst.locator(".latest-score"))
                expect(card).to_have_count(1,timeout=30000)
                assert card.get_attribute("data-paper")==saved_paper
                card.locator("details.history > summary").click()
                card.locator(".master-history-body > button").first.click()
                expect(dst.locator("#results .result-score-heading h3")).to_contain_text("Score: 1.00 /",timeout=30000)
                expect(dst.locator("#results")).to_contain_text("Individual answer review is unavailable")
                expect(dst.locator("#results .answer-review")).to_have_count(0)
                assert dst.evaluate("k=>localStorage.getItem(k)","nursing-master-series-v1:history:"+saved_paper)==exported["nursing-master-series-v1:history:"+saved_paper]
                dst.get_by_role("button",name="Back to Mock Series").click()
                card=dst.locator(".card[data-paper]").filter(has=dst.locator(".latest-score"))
                card.get_by_role("button",name="Resume paused practice").click()
                expect(dst.get_by_text("Practice paused",exact=True)).to_be_visible(timeout=30000)
                dst.get_by_role("button",name="Resume Timer").click()
                expect(dst.locator("#exam .palette button").first).to_be_visible(timeout=30000)
                dst.get_by_role("button",name="Next Question",exact=True).click()
                resumed=dst.evaluate("k=>JSON.parse(localStorage.getItem(k))",active_key)
                assert resumed["id"]=="flex-fixture" and resumed["current"]==1 and "pausedAt" not in resumed
                assert resumed["answers"]=={} and resumed["timing"]["questionMs"]
                assert isinstance(resumed["timing"]["sectionMs"],dict)
                assert src.evaluate("Object.fromEntries(Object.entries(localStorage))")==before
            context.close()
        browser.close()
    print("Study backup v2: old/new isolated origins, desktop and 390/320 mobile, consent, history, no uploads, exact source preserved.")
finally:
    for server in servers:
        server.shutdown()
        server.server_close()
