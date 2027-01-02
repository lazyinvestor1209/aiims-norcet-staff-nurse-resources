"""Focused SSC workspace layout and shared action regression, using only local synthetic learner state."""
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
import re
from urllib.parse import urlencode
from playwright.sync_api import sync_playwright, expect

site = Path(__file__).resolve().parent
manifest = json.loads((site / "ssc-data/v2/manifest.json").read_bytes())
series_id = "cgl-2026-tier1"
mocks = [m for m in manifest["mocks"] if m["seriesId"] == series_id]
assert mocks, "A reviewed CGL series is required"
# Exact admitted special is not an ordinary serial slot. Keep the reviewed
# regular schedule unchanged; only a genuine active pointer can add CGL14.
special_id="cgl-2026-tier1-mock-14"
literals=re.findall(r"(?m)^\s*const SPECIAL_RELEASE=(null|\{[^\n]*\});\s*$",(site/"practice-schedule.js").read_text())
assert len(literals)==1
release=json.loads(literals[0])
special_admitted=release is not None
if special_admitted:
    exact=[r for r in release["admissions"] if r["id"]==special_id and r["group"]==series_id]
    assert len(exact)==1 and all(exact[0][k] is True for k in ("reviewed","nativeVerified","languageVerified","scoringVerified","releaseVerified"))
assert sum(m["id"]==special_id for m in mocks)==int(special_admitted)
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(site)))
Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/exams.html?"

def route(**params):
    return base + urlencode({"exam": "ssc", **params})

def no_overflow(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"), page.url

def chapter_cta_geometry(page):
    nav=page.locator('nav.master-chapter-actions:visible')
    expect(nav).to_have_count(1)
    cards=nav.locator(':scope > .master-chapter-action')
    expect(cards).to_have_count(2)
    expect(nav.locator('.studio-action,.progress-focus-card')).to_have_count(0)
    geometry=nav.evaluate("""e=>{const cards=[...e.querySelectorAll(':scope > .master-chapter-action')],r=cards.map(x=>x.getBoundingClientRect()),titles=cards.map(x=>x.querySelector('strong').getBoundingClientRect()),counts=cards.map(x=>x.querySelector('small').getBoundingClientRect());return {aligned:Math.abs(r[0].top-r[1].top)<=1&&Math.abs(r[0].height-r[1].height)<=1&&Math.abs(r[0].width-r[1].width)<=1&&Math.abs(titles[0].top-titles[1].top)<=1&&Math.abs(counts[0].bottom-counts[1].bottom)<=1,fit:r.every(x=>x.height>=44&&x.left>=-1&&x.right<=innerWidth+1),sideBySide:r[0].right<=r[1].left+1,rects:r.map(x=>[x.x,x.y,x.width,x.height]),titleTops:titles.map(x=>x.top),countBottoms:counts.map(x=>x.bottom),styles:cards.map(x=>{const s=getComputedStyle(x);return [s.width,s.height,s.padding,s.alignItems,s.justifyContent,s.gridTemplateRows]})}}""")
    assert geometry["aligned"] and geometry["fit"] and geometry["sideBySide"],(page.url,geometry)
    no_overflow(page)

def rank_notice(page):
    notice=page.locator(".exam-rank-notice")
    expect(notice).to_have_count(1,timeout=30000)
    expect(notice).to_be_visible()
    expect(notice.locator(".exam-rank-label")).to_have_text("All India Rank · Coming soon")
    compact=notice.evaluate("e=>Boolean(e.closest('.practice-series-context'))")
    if compact: expect(notice.locator(".exam-rank-copy")).to_have_count(0)
    else: expect(notice.locator(".exam-rank-copy")).to_have_text("National ranks and leaderboards are not available yet.")
    expect(notice.locator("a,button,input,[tabindex]")).to_have_count(0)
    box=notice.evaluate("""e=>{
      const r=e.getBoundingClientRect(),label=e.querySelector('.exam-rank-label'),copy=e.querySelector('.exam-rank-copy'),a=label.getBoundingClientRect(),b=copy?.getBoundingClientRect(),s=getComputedStyle(e);
      return {fit:r.left>=-2&&r.right<=innerWidth+2&&a.left>=r.left&&a.right<=r.right&&(!b||b.left>=r.left&&b.right<=r.right),
              ink:s.color,paper:s.backgroundColor,label:getComputedStyle(label).color,labelBg:getComputedStyle(label).backgroundColor};
    }""")
    assert box["fit"] and box["ink"]!=box["paper"] and box["label"]!=box["labelBg"],(page.url,box)
    no_overflow(page)
    return notice

def header(page, title, kicker_visible):
    box = page.locator(".ssc-workspace .exam-page-heading")
    expect(box).to_have_count(1)
    expect(box.get_by_role("heading", name=title, exact=True)).to_be_visible()
    result = box.evaluate("""e=>{
      const h=e.querySelector('h1'),k=e.querySelector('.kicker'),r=e.getBoundingClientRect(),p=h.getBoundingClientRect(),a=k.getBoundingClientRect();
      return {left:p.left-r.left,kicker:a.left-r.left,kickerVisible:getComputedStyle(k).display!=='none'&&a.width>0&&a.height>0,padding:parseFloat(getComputedStyle(e).paddingLeft)}
    }""")
    assert result["left"] >= 8 and result["padding"] >= 8, (page.url,result)
    assert result["kickerVisible"] == kicker_visible, (page.url,result,kicker_visible)
    if kicker_visible: assert result["kicker"] >= 8 and abs(result["left"]-result["kicker"]) <= 2, (page.url,result)
    return box, result

def stat_values(box):
    return box.locator(".stat").evaluate_all("rows=>Object.fromEntries(rows.map(r=>[r.querySelector('span').textContent,r.querySelector('strong').textContent]))")

def compact_stats(box, width, expected):
    expect(box.locator(".stat")).to_have_count(len(expected))
    assert stat_values(box) == expected, stat_values(box)
    result = box.evaluate("""e=>{
      const cells=[...e.children].map(x=>x.getBoundingClientRect());
      return {height:e.getBoundingClientRect().height,rows:new Set(cells.map(x=>Math.round(x.top))).size,
        widest:Math.max(...cells.map(x=>x.height)),fit:cells.every(x=>x.width>=0&&x.right<=e.getBoundingClientRect().right+2)}
    }""")
    assert result["fit"] and result["widest"] <= 80, (width,result)
    assert result["rows"] == (1 if width>700 else (len(expected)+1)//2), (width,result)
    assert result["height"] <= (88 if width>700 else ((len(expected)+1)//2)*86), (width,result)

def action_visual(action):
    return action.evaluate("""a=>{
      const c=getComputedStyle(a),face=getComputedStyle(a,'::before'),rect=a.getBoundingClientRect();
      const probe=document.createElement('span');probe.style.backgroundColor='var(--ds-action)';probe.style.color='var(--ds-on-action)';a.append(probe);
      const colors=getComputedStyle(probe),result={height:rect.height,width:rect.width,face:face.backgroundColor,expected:colors.backgroundColor,color:c.color,expectedText:colors.color,font:c.fontSize,weight:c.fontWeight,position:c.position};
      probe.remove();return result
    }""")

def shared_action(action):
    expect(action).to_be_visible()
    measured=action_visual(action)
    assert measured["height"]>=44 and measured["width"]>=44, measured
    assert measured["position"]=="relative" and measured["face"]==measured["expected"] and measured["color"]==measured["expectedText"], measured
    assert measured["font"]=="12px", measured
    return measured

def state_snapshot(page):
    return page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('sarkaripe-exam:ssc:')||/^nursing-(routine|marks|recent|completion|study-streak)/.test(k)).sort().map(k=>[k,localStorage.getItem(k)]))""")

def seed(page):
    return page.evaluate("""async()=>{
      const D=SarkariPeSSCData,L=SarkariPeSSCSourceV2.browserLoader(),M=await L.manifest(),mock=M.mocks.find(m=>m.seriesId==='cgl-2026-tier1');
      const practiceChapter=M.chapters.find(c=>c.practiceCount>=2),practice=await L.practice(M,practiceChapter.id),items=D.practiceQuestions(practice);
      D.recordPractice(localStorage,items[0],items[0].answer);D.recordPractice(localStorage,items[1],(items[1].answer+1)%4);
      const data=await L.mock(M,mock.id),now=Date.now(),a=D.makeAttempt(data,mock.id,now-30000,'strict');
      for(let i=0;i<3;i++)D.choose(a,i,(a.questionOrder[i].answer+1)%4,now-20000);
      D.finish(a,now-10000);D.save(localStorage,a);
      const b=D.makeAttempt(data,mock.id,now-5000,'flexible');
      D.choose(b,3,b.questionOrder[3].answer,now-3000);D.choose(b,4,b.questionOrder[4].answer,now-2000);D.save(localStorage,b);
      localStorage.setItem('nursing-routine-v1','{"days":{},"banks":{},"outcomes":{}}');
      const counts=D.catalogCounts(M),activity=D.activitySummary(localStorage,M),progress=D.practiceSummary(localStorage,M);
      return {counts,activity:activity.daily.solved,unique:progress.unique,score:a.result.score}
    }""")

def visit(page, url, title):
    page.goto(url,wait_until="domcontentloaded")
    expect(page.locator(".ssc-workspace")).to_be_visible(timeout=30000)
    expect(page.get_by_role("heading",name=title,exact=True)).to_be_visible(timeout=30000)
    no_overflow(page)

try:
    with sync_playwright() as p:
        browser=p.chromium.launch()
        for width,height in [(1440,900),(390,844),(320,720)]:
            with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce",service_workers="block",timezone_id="Asia/Kolkata") as ctx:
                page=ctx.new_page()
                page.clock.install(time=datetime(2026,12,29,12,0,tzinfo=timezone.utc))
                visit(page,route(library=1),"Chapters")
                library=page.locator(".exam-library-heading")
                gutter=library.evaluate("e=>e.querySelector('h1').getBoundingClientRect().left-e.getBoundingClientRect().left")
                kicker_visible=library.locator(".kicker").is_visible()
                assert gutter >= 8, (width,gutter)
                expected=seed(page)
                assert expected["activity"]==7 and expected["unique"]==2 and expected["score"]==-1.5, expected
                snapshot=state_snapshot(page)
                visit(page,route(progress=1),"My progress")
                progress,geometry=header(page,"My progress",kicker_visible)
                assert abs(geometry["left"]-gutter)<=2,(width,gutter,geometry)
                counts=expected["counts"]
                overview=page.evaluate("c=>Object.fromEntries([['Available questions',c.total],['Practice questions',c.practice],['Mock questions',c.mock],['Practice chapters',c.practiceChapters],['Full mocks',c.mocks]].map(([label,value])=>[label,value.toLocaleString('en-IN')]))",counts)
                compact_stats(page.locator(".ssc-progress-overview .exam-overview-stats"),width,overview)
                expect(page.locator(".ssc-progress-overview > strong")).to_have_text(f"{int(100*2/counts['practice']+.5)}% completed · 2 reviewed questions practised")
                expect(page.get_by_text("7 answers recorded today.",exact=True)).to_be_visible()
                expect(page.get_by_text("Study recorded today.",exact=True)).to_be_visible()
                library_action=shared_action(progress.get_by_role("link",name="Library",exact=True))
                for query,title in [({"metrics":1},"Study metrics"),({"saved":1},"Saved questions"),({"resume":1},"Resume study")]:
                    visit(page,route(**query),title)
                    top,g=header(page,title,kicker_visible)
                    assert abs(g["left"]-gutter)<=2,(width,title,g)
                    shared_action(top.get_by_role("link",name="Library",exact=True))
                    no_overflow(page)
                # The study progress assertions above use their original fixed day.
                # Move only this catalogue phase to the fixed IST release anchor.
                page.clock.set_system_time(datetime(2026,12,31,5,30,tzinfo=timezone.utc))
                visit(page,route(mocks=1,series=series_id),mocks[0]["seriesTitle"])
                series,geometry=header(page,mocks[0]["seriesTitle"],kicker_visible)
                assert abs(geometry["left"]-gutter)<=2,(width,gutter,geometry)
                rules=page.locator(".ssc-mock-series .compact-series-rules")
                expect(rules).not_to_have_attribute("open","")
                rules.locator(":scope > summary").click()
                compact_stats(rules.locator(".exam-overview-stats"),width,{"Published full mocks":str(len(mocks)),"Tests attempted":"2","Strict best score":"-1.5","Flexible best score":"—"})
                rules.locator(":scope > summary").click()
                expect(rules).not_to_have_attribute("open","")
                expect(series).to_contain_text("100 questions · 60 min · +2 correct / −0.5 incorrect")
                rank_notice(page)
                # Whole-mock labels are distinct from question difficulty.
                cards=page.locator(".ssc-mock-series-card")
                reviewed=page.locator(".ssc-mock-series-card[data-ssc-mock='cgl-2026-tier1-mock-01'] .mock-difficulty-badge")
                expect(reviewed).to_have_text("L3 Moderate")
                expect(reviewed.locator("rect")).to_have_count(6)
                expect(reviewed.locator("rect.mock-difficulty-filled")).to_have_count(3)
                expect(reviewed.locator("svg")).to_have_attribute("aria-hidden","true")
                difficulty_filter=page.get_by_label("Mock difficulty",exact=True)
                expect(page.get_by_role("combobox",name="Mock difficulty",exact=True)).to_have_count(1)
                filter_geometry=page.locator(".ssc-mock-series .series-filter-toolbar>.mock-difficulty-controls").evaluate("e=>{const c=e.querySelector('.mock-difficulty-count').getBoundingClientRect(),s=e.querySelector('select').getBoundingClientRect();return {aligned:c.right<=s.left+1,compact:s.width<e.clientWidth,touchTarget:s.height>=44,countRight:c.right,selectLeft:s.left,selectWidth:s.width,selectHeight:s.height,controlsWidth:e.clientWidth}}")
                assert filter_geometry["aligned"] and filter_geometry["compact"] and filter_geometry["touchTarget"],(width,filter_geometry)
                difficulty_filter.select_option("L3")
                assert page.locator(".ssc-mock-series-card:visible").count()>=1
                assert page.locator(".ssc-mock-series-card:visible:not([data-mock-difficulty=L3])").count()==0
                difficulty_filter.select_option("pending")
                assert page.locator(".ssc-mock-series-card:visible:not([data-mock-difficulty=pending])").count()==0
                difficulty_filter.select_option("all")
                expect(cards.locator(".mock-difficulty-badge")).to_have_count(len(mocks))
                assert state_snapshot(page)==snapshot
                actions=page.locator(".exam-series-grid .exam-series-card-actions").get_by_role("link",name="Open Mock Test",exact=True)
                scheduled=page.evaluate("ids=>Object.fromEntries(ids.map(id=>[id,SarkariPePracticeSchedule.state('cgl-2026-tier1',id).phase]))",[m["id"] for m in mocks])
                assert set(scheduled)=={m["id"] for m in mocks}
                assert {i for i,v in scheduled.items() if v=="live"}=={"cgl-2026-tier1-mock-05"}
                regular_upcoming={'cgl-2026-tier1-mock-%02d'%n for n in (6,7,8,9,10,11,12)}
                expected_upcoming=regular_upcoming|({special_id} if special_admitted else set())
                assert {i for i,v in scheduled.items() if v=="upcoming"}==expected_upcoming
                if special_admitted:
                    special_card=page.locator('[data-ssc-mock="'+special_id+'"]')
                    expect(special_card).to_contain_text('SSC CGL Tier I · New Year 2027 Special Mock')
                    expect(special_card.locator('.practice-window-status')).to_have_text('Locked')
                assert {i for i,v in scheduled.items() if v=="past"}=={'cgl-2026-tier1-mock-%02d'%n for n in (1,2,3,4)}
                expect(cards).to_have_count(len(mocks))
                for m in mocks:
                    exact=page.locator('[data-ssc-mock="'+m["id"]+'"]')
                    expect(exact).to_have_count(1)
                    expect(exact.locator(".practice-window")).to_have_attribute("data-practice-phase",scheduled[m["id"]])
                    if scheduled[m["id"]]=="upcoming":
                        expect(exact.get_by_role("link",name="Open Mock Test",exact=True)).to_have_count(0)
                        expect(exact.locator(".practice-window-status")).to_have_text("Locked")
                        expect(exact.locator(".practice-lock-icon")).to_be_visible()
                        expect(exact.locator(".practice-window-lock")).to_have_count(0)
                    else:
                        expect(exact.get_by_role("link",name="Open Mock Test",exact=True)).to_have_count(1)
                expect(actions).to_have_count(sum(phase!="upcoming" for phase in scheduled.values()))
                primary=page.locator('[data-ssc-mock="cgl-2026-tier1-mock-01"]').get_by_role("link",name="Open Mock Test",exact=True)
                for action in actions.all():
                    visual=shared_action(action)
                    assert visual["font"]==library_action["font"] and visual["weight"]==library_action["weight"],visual
                for preset in ("system","sky","mint","sand","midnight","forest"):
                    page.evaluate("p=>SarkariPeThemes.set(p)",preset)
                    shared_action(primary)
                    shared_action(series.get_by_role("link",name="← All SSC test series",exact=True))
                    rank_notice(page)
                    chapter_cta_geometry(page)
                    no_overflow(page)
                # Keyboard focus and the actual Open Mock Test route. Do not start a test.
                primary.focus()
                page.keyboard.press("Tab")
                page.keyboard.press("Shift+Tab")
                expect(primary).to_be_focused()
                assert primary.evaluate("a=>parseFloat(getComputedStyle(a).outlineWidth)>=2")
                target=primary.get_attribute("href")
                assert f"/ssc/mock-tests/{series_id}-mock-" in target and "?" not in target
                assert primary.get_attribute("aria-describedby")
                page.keyboard.press("Enter")
                expect(page.locator("#ssc-mock-reader")).to_be_visible(timeout=30000)
                expect(page.locator(".ssc-mock-landing-heading")).to_be_visible(timeout=30000)
                expect(page.locator(".ssc-mock-landing-heading .mock-difficulty-badge")).to_have_text("L3 Moderate")
                page.get_by_role("button",name="Open Mock Test",exact=True).click()
                dialog=page.locator("dialog.exam-instructions[open]")
                expect(dialog.locator(".mock-difficulty-badge")).to_have_text("L3 Moderate")
                dialog.get_by_role("button",name="Next",exact=True).click()
                expect(dialog.locator(".mock-difficulty-badge")).to_have_text("L3 Moderate")
                dialog.get_by_role("button",name="Cancel",exact=True).click()
                assert state_snapshot(page)==snapshot
                visit(page,route(mocks=1,series=series_id),mocks[0]["seriesTitle"])
                card=page.locator('[data-ssc-mock="cgl-2026-tier1-mock-01"]')
                expect(card).to_have_class(re.compile("exam-clickable-card"))
                expect(card.locator("a")).to_have_count(1)
                expect(card.locator("[tabindex],button")).to_have_count(0)
                assert card.locator("a").get_attribute("href")==target
                card.evaluate("el=>{el.tabIndex=-1}")
                if width<600: card.locator("h3.exam-series-card-title").tap()
                else: card.locator("h3.exam-series-card-title").click()
                expect(page.locator("#ssc-mock-reader")).to_be_visible(timeout=30000)
                expect(page.locator(".ssc-mock-landing-heading")).to_be_visible(timeout=30000)
                expect(page.locator(".ssc-mock-exam:visible")).to_have_count(0)
                expect(page.locator(".exam-rank-notice")).to_have_count(0)
                assert state_snapshot(page)==snapshot,"SSC or Nursing learner history mutated during read-only navigation"
                no_overflow(page)
                # Card background and original anchor lead to the same published series.
                page.goto(route(mocks=1),wait_until="domcontentloaded")
                cgl=page.locator(".ts-card[data-series-id='"+series_id+"']")
                expect(cgl).to_have_class(re.compile("exam-clickable-card"),timeout=30000)
                primary=cgl.get_by_role("link",name="Open Series ›",exact=True)
                expect(primary).to_be_visible()
                assert primary.get_attribute("aria-describedby")
                target=primary.get_attribute("href")
                assert target.endswith(f"/ssc/mock-tests/{series_id}/")
                cgl.evaluate("el=>{el.closest('main').tabIndex=-1}")
                if width<600: cgl.locator("h2").tap()
                else: cgl.locator("h2").click()
                expect(page.locator(".ssc-mock-series")).to_be_visible(timeout=30000)
                assert page.url.endswith(f"/ssc/mock-tests/{series_id}/") and state_snapshot(page)==snapshot
                # Secondary official-source link retains its own action, not the card's primary navigation.
                origin=base.split('/exams.html?',1)[0]
                page.goto(origin+'/exams.html?exam=all&mocks=1',wait_until="domcontentloaded")
                nursing=page.locator(".ts-card[data-series-id=norcet-mains-practice]")
                expect(nursing).to_have_class(re.compile("exam-clickable-card"),timeout=30000)
                # Cancel the official external navigation in a test-only listener, and ensure it never invokes the primary.
                nursing.evaluate("""e=>{window.__primaryHits=0;e.querySelector('.ts-open').addEventListener('click',()=>window.__primaryHits++);e.querySelector('.ts-source').addEventListener('click',event=>event.preventDefault())}""")
                if width<600: nursing.locator(".ts-source").tap()
                else: nursing.locator(".ts-source").click()
                assert page.evaluate("window.__primaryHits")==0 and "exam=all" in page.url
                # Verify an independent native control without canceling its default event.
                nursing.evaluate("""e=>{const b=document.createElement("button");b.type="button";b.textContent="Synthetic fixture";e.append(b);b.click();b.remove()}""")
                assert page.evaluate("window.__primaryHits")==0 and "exam=all" in page.url
                # Text selection in a card is not a request to navigate.
                nursing.evaluate("""e=>{const h=e.querySelector("h2"),range=document.createRange();range.selectNodeContents(h);const selection=window.getSelection();selection.removeAllRanges();selection.addRange(range);h.click();selection.removeAllRanges()}""")
                assert page.evaluate("window.__primaryHits")==0 and "exam=all" in page.url
                # Every catalog reuses the same, informational notice and does not duplicate it.
                origin=base.split('/exams.html?',1)[0]
                for url in (route(mocks=1),origin+'/exams.html?exam=all&mocks=1',origin+'/master-series.html'):
                    page.goto(url,wait_until='domcontentloaded')
                    rank_notice(page)
                    if url.endswith('/master-series.html'):
                        nursing_badge=page.locator("#catalog .card[data-paper='Mock-Tests/NORCET-Mains-Test-Series-001-160-v2.md'] .mock-difficulty-badge")
                        expect(nursing_badge).to_have_text("L3 Moderate",timeout=30000)
                        expect(nursing_badge.locator("rect")).to_have_count(6)
                        expect(nursing_badge.locator("rect.mock-difficulty-filled")).to_have_count(3)
                        master_filter=page.get_by_label("Mock difficulty",exact=True)
                        expect(page.get_by_role("combobox",name="Mock difficulty",exact=True)).to_have_count(1)
                        master_filter.select_option("L3")
                        assert page.locator("#catalog .card[data-paper]:visible:not([data-archived]):not([data-mock-difficulty=L3])").count()==0
                        master_filter.select_option("all")
                        no_overflow(page)
                    for preset in ('system','sky','mint','sand','midnight','forest'):
                        page.evaluate('p=>SarkariPeThemes.set(p)',preset)
                        rank_notice(page)
                        if url.endswith('/master-series.html') or url==route(mocks=1): chapter_cta_geometry(page)
                assert state_snapshot(page)==snapshot,'Catalog-only rank notice changed learner history'
                print(f"SSC progress/header/series shared controls: {width}px, inventory and synthetic study/score/attempt state preserved",flush=True)
        browser.close()
finally:
    server.shutdown()
    server.server_close()
