"""Run browser integration checks against the actual built chapter snapshot."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
import json, tempfile, time, re
from threading import Thread
from urllib.parse import urljoin, urlencode, unquote, urlsplit, quote
from playwright.sync_api import sync_playwright, expect

site = Path(__file__).resolve().parent
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(site)))
Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}/"
sample = "Chapters/Respiratory-System/MCQs/Day-01-Complete-Respiratory-Anatomy-Physiology.md"

def ready(page):
    expect(page.locator("#status")).to_have_text(__import__("re").compile(r"^Live source"), timeout=30000)
    expect(page.locator("#reader-title")).to_be_visible(timeout=10000)
    context=page.locator(".mobile-bank-context")
    if context.count():
        expect(context.locator(":scope > summary")).to_be_visible()
        if context.get_attribute("open") is None:
            expect(context.locator(".bank-practice-table")).to_be_hidden()
        expect(page.locator(".bank-supporting-references")).not_to_have_attribute("open","")
        expect(page.locator(".bank-support-table a").first).to_be_attached()
    elif page.locator("#unified-pyq,#unified-mcq").count():
        expect(page.locator("#unified-pyq,#unified-mcq")).to_be_visible(timeout=10000)
    elif page.locator("nav.primary-chapter-links").count():
        expect(page.locator("nav.primary-chapter-links")).to_be_visible(timeout=10000)
        expect(page.locator("#reader-sections-panel")).to_be_hidden()
        expect(page.locator("#content h1:visible")).to_have_count(0)
    elif page.locator("#content>.folder-summary").count():
        theory_notes=page.locator("#reader-theory-notes")
        if theory_notes.count():
            expect(page.locator("#reader-concept-videos")).to_have_attribute("open","")
            expect(theory_notes).not_to_have_attribute("open","")
            expect(page.locator("#content .file-card").first).to_be_hidden()
            theory_notes.locator(":scope > summary").click()
        expect(page.locator("#content>.folder-summary")).to_be_visible(timeout=10000)
        expect(page.locator("#content>h1:visible")).to_have_count(0)
        # Status and the first satisfying frame are not proof that asynchronous
        # directory rendering/fonts have settled. Require consecutive real
        # animation frames satisfying the original geometry; assert that same
        # measured sample instead of racing a separate evaluation.
        geometry="""async()=>{
          const measure=()=>{const e=document.querySelector("#content>.folder-summary"),f=document.querySelector("#content>.inline-search-bar .inline-search-toggle");if(!e||!f)return null;const r=e.getBoundingClientRect(),b=f.getBoundingClientRect();return {summary:{x:r.x,y:r.y,w:r.width,h:r.height,right:r.right,center:r.top+r.height/2},filter:{x:b.x,y:b.y,w:b.width,h:b.height,center:b.top+b.height/2},grid:getComputedStyle(e.parentElement).gridTemplateColumns}};
          let stableSince=null;const start=performance.now();
          do {
            await new Promise(requestAnimationFrame);
            const m=measure(),now=performance.now();
            if(!m||m.filter.h<44||Math.abs(m.summary.center-m.filter.center)>3||m.summary.right>m.filter.x+2){stableSince=null;continue}
            if(stableSince===null)stableSince=now;
            if(now-stableSince>=180)return m;
          }while(performance.now()-start<5000);
          return null;
        }"""
        expect(page.locator("#content>.inline-search-bar .inline-search-toggle")).to_be_visible()
        try:
            measured=page.evaluate(geometry)
            assert measured is not None, "Folder geometry never stabilized within 5 seconds"
        except Exception:
            print("Folder geometry failure:",page.url,page.viewport_size,page.locator("#content>.folder-summary").evaluate("""e=>{const f=e.parentElement.querySelector(".inline-search-toggle"),r=e.getBoundingClientRect(),b=f.getBoundingClientRect();return {summary:{x:r.x,y:r.y,w:r.width,h:r.height},filter:{x:b.x,y:b.y,w:b.width,h:b.height},grid:getComputedStyle(e.parentElement).gridTemplateColumns}}"""),flush=True)
            raise
        r,b=measured["summary"],measured["filter"]
        assert b["h"]>=44 and abs(r["center"]-b["center"])<=3 and r["right"]<=b["x"]+2, "Folder item count and filter should share one row"
        if page.viewport_size["width"]<=600 or "Anatomy-and-Physiology" in page.url:
            print("Stable folder geometry:",page.url,page.viewport_size,measured,flush=True)
        if theory_notes.count():
            theory_notes.locator(":scope > summary").click()
            expect(page.locator("#content .file-card").first).to_be_hidden()
    elif page.viewport_size["width"]>600:
        expect(page.locator("#content h1").first).to_be_visible(timeout=10000)

def no_overflow(page):
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2"), "Horizontal overflow"


def acknowledge_exam_instructions(page,expected_mode=None,exercise_back=False):
    dialog=page.locator("dialog.exam-instructions")
    expect(dialog).to_be_visible()
    expect(dialog.get_by_role("heading",name="General instructions",exact=True)).to_be_visible()
    expect(dialog.get_by_text("Read these before you start. The timer has not started.",exact=True)).to_be_visible()
    before=page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-attempt-v1:')||k.startsWith('nursing-master-series-v1:')).sort().map(k=>[k,localStorage.getItem(k)]))""")
    expect(page.locator("#exam:visible,.quiz-timer-ring:visible")).to_have_count(0)
    dialog.get_by_role("button",name="Next",exact=True).click()
    ready_button=dialog.get_by_role("button",name="I am ready to begin",exact=True)
    expect(ready_button).to_be_disabled()
    expect(dialog.get_by_text("Maximum marks",exact=True)).to_be_visible()
    if expected_mode:
        expect(dialog.get_by_role("radio",name=expected_mode,exact=True)).to_be_checked()
    if exercise_back:
        dialog.get_by_role("button",name="Previous",exact=True).click()
        expect(dialog.get_by_role("heading",name="General instructions",exact=True)).to_be_visible()
        dialog.get_by_role("button",name="Next",exact=True).click()
        expect(ready_button).to_be_disabled()
    assert page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-attempt-v1:')||k.startsWith('nursing-master-series-v1:')).sort().map(k=>[k,localStorage.getItem(k)]))""")==before
    no_overflow(page)
    assert dialog.evaluate("e=>e.scrollWidth<=e.clientWidth+2"), "Instructions overflow horizontally"
    dialog.get_by_role("checkbox",name="I have read and understood the instructions.").check()
    expect(ready_button).to_be_enabled()
    ready_button.click()
    expect(dialog).to_have_count(0)


def verify_neutral_result_theme(page):
    hero=page.locator(".result-hero")
    expect(hero).to_have_attribute("data-performance","review")
    # Check the real low-score result across all resolved presets. The sibling
    # developing state shares the same cascade; probe its CSS without modifying scores.
    previous=page.evaluate("SarkariPeThemes.get().preference")
    try:
        for preset in ("system","sky","mint","sand","midnight","forest","ember"):
            page.evaluate("p=>SarkariPeThemes.set(p)",preset)
            for state in ("review","developing"):
                hero.evaluate("(e,p)=>e.dataset.performance=p",state)
                actual=hero.evaluate("""e=>{
                  const style=getComputedStyle(e),probe=document.createElement('span');e.append(probe);
                  probe.style.color='var(--paper)';const paper=getComputedStyle(probe).color;probe.remove();
                  const luminance=c=>{const a=c.match(/[\\d.]+/g).slice(0,3).map(x=>Number(x)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4);return .2126*a[0]+.7152*a[1]+.0722*a[2]};
                  const contrast=(a,b)=>{const vals=[luminance(a),luminance(b)].sort((x,y)=>y-x);return (vals[0]+.05)/(vals[1]+.05)};
                  const copy=getComputedStyle(e.querySelector('.result-copy p:last-child')),score=getComputedStyle(e.querySelector('.result-score'));
                  return {neutral:style.backgroundImage==='none'&&style.backgroundColor===paper,body:contrast(style.color,paper),advice:contrast(copy.color,paper),score:contrast(score.color,score.backgroundColor)};
                }""")
                assert actual["neutral"] and min(actual["body"],actual["advice"],actual["score"])>=4.5,(preset,state,actual)
    finally:
        hero.evaluate("e=>e.dataset.performance='review'")
        page.evaluate("p=>SarkariPeThemes.set(p)",previous)


def verify_chapter_folders(page):
    destinations=page.locator("nav.primary-chapter-links")
    expect(destinations).to_be_visible()
    assert destinations.evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(' ').length>=2 && e.scrollWidth<=e.clientWidth+2")
    for folder in ("MCQs","Concepts","Mock-Tests","Previous-Year-Questions"):
        link=destinations.locator(f"[data-study-section='{folder}']")
        expect(link).to_be_visible()
        assert link.evaluate("(a,f)=>SarkariPeStudyRoutes.sourceFromURL(new URL(a.href)).endsWith('/'+f+'/')",folder)
    topics=page.locator(".chapter-topic-disclosure")
    expect(topics).to_have_attribute("open","")
    filter_button=topics.locator(".compact-index .inline-search-toggle")
    expect(filter_button).to_be_visible()
    assert filter_button.bounding_box()["height"]>=44
    assert filter_button.evaluate("e=>Math.abs(e.getBoundingClientRect().top-e.closest('.chapter-topic-disclosure').querySelector('summary').getBoundingClientRect().top)<8")
    for folder in ("External-Practice-MCQs","Revision"):
        extra=topics.locator(f".chapter-topic-shortcuts [data-study-section='{folder}']")
        if extra.count():
            expect(extra).to_be_visible()
            assert extra.evaluate("(a,f)=>SarkariPeStudyRoutes.sourceFromURL(new URL(a.href)).endsWith('/'+f+'/')",folder)
    expect(page.locator(".index-resource-group").first).to_be_visible()
    expect(page.locator(".index-resource-group[open]")).to_have_count(0)
    expect(page.locator("#original-index")).not_to_have_attribute("open","")
    expect(page.locator(".outline-card")).not_to_have_attribute("open","")
    for kind in ("theory","mcq","mock","pyq"):
        group=page.locator(f".index-resource-group[data-kind={kind}]")
        expect(group).to_have_count(1)
        summary=group.locator(":scope > summary")
        assert summary.bounding_box()["height"]>=44, f"Chapter folder {kind} below 44px"
        summary.click()
        expect(group).to_have_attribute("open","")
        expect(page.locator(".index-resource-group[open]")).to_have_count(1)
        expect(group.locator(".index-link-list")).to_be_visible()
        assert group.locator(".index-link-list a[href]").evaluate_all("""(els,k)=>els.every(a=>{
            const path=SarkariPeStudyRoutes.sourceFromURL(new URL(a.href));
            if(!path)return true;
            const type=getResourceMeta(path).type;
            const folder=path.split('/')[2];
            return (type==='Mock test'||type==='Draft question set'?'mock':({Concepts:'theory',MCQs:'mcq','Mock-Tests':'mock','Previous-Year-Questions':'pyq'}[folder]||'other'))===k;
        })""",kind)
        summary.click()
        expect(group).not_to_have_attribute("open","")
        no_overflow(page)
    outline_control="#reader-panel-toggle-1" if page.viewport_size["width"]<=600 else ".outline-card > summary"
    for selector in ("#original-index > summary",outline_control):
        assert page.locator(selector).bounding_box()["height"]>=44, f"{selector} below 44px"
    expect(page.locator(".index-resource-group[open]")).to_have_count(0)
    topics.locator(":scope > summary").click()


def verify_month_outcomes(page):
    # Isolated browser fixture. Restore exact previous history, including absent storage.
    backup=page.evaluate("()=>localStorage.getItem(routineKey)")
    year=page.locator("#study-history-year")
    old_year=year.input_value()
    disclosure=page.locator("#metrics-personal .history-disclosure").first
    was_open=disclosure.get_attribute("open") is not None
    try:
        page.evaluate("""()=>{const d=emptyRoutine();d.days={'2020-12-01':{fixture:['a','a','b','legacy']},'2020-12-02':{fixture:['c','d']}};d.outcomes={'2020-12-01':{fixture:{a:'correct',b:'incorrect',skip:'skipped'}},'2020-12-02':{fixture:{c:'correct',d:'correct'}},'2020-11-01':{fixture:{skip:'skipped'}}};localStorage.setItem(routineKey,JSON.stringify(d));document.dispatchEvent(new CustomEvent('study-progress-change'))}""")
        if not was_open:
            disclosure.locator(":scope > summary").click()
        year.select_option("rolling")
        assert page.locator(".history-month").evaluate_all("els=>els.map(e=>e.dataset.month).join()===rollingMonthKeys().join()")
        expect(page.locator(".history-year-summary")).to_be_visible()
        # Exercise the rolling range with two months and an excluded older month.
        page.evaluate("""()=>{const d=JSON.parse(localStorage.getItem(routineKey));const keys=rollingMonthKeys();const t=localDay(),p=keys[1]+'-01',old=offsetDay(keys[11]+'-01',-1);d.days[t]={rolling:['a','a','b']};d.outcomes[t]={rolling:{a:'correct',b:'incorrect',skip:'skipped'}};d.days[p]={rolling:['c']};d.outcomes[p]={rolling:{c:'correct'}};d.days[old]={rolling:['excluded']};d.outcomes[old]={rolling:{excluded:'incorrect'}};localStorage.setItem(routineKey,JSON.stringify(d));document.dispatchEvent(new CustomEvent('study-progress-change'))}""")
        annual=page.locator(".history-year-summary")
        for kind,value in [('total','4'),('solved','3'),('correct','2'),('incorrect','1'),('unanswered','1'),('accuracy','66.7%')]:
            expect(annual.locator(f'.history-outcome[data-kind="{kind}"] .history-outcome-value')).to_have_text(value)
        assert page.locator(".history-month").evaluate_all("els=>{const tops=els.map(e=>e.getBoundingClientRect().top);return innerWidth>=1050?tops.every((t,i)=>!i||(i%2===1?t===tops[i-1]:t>tops[i-1])):tops.every((t,i)=>!i||t>tops[i-1])}")
        year.select_option("2020")
        month=page.locator('[data-month="2020-12"]')
        for kind,value in [('total','6'),('solved','5'),('correct','3'),('incorrect','1'),('unanswered','1'),('accuracy','75.0%')]:
            expect(month.locator(f'.history-outcome[data-kind="{kind}"] .history-outcome-value')).to_have_text(value)
        for kind,value in [('correct','75.0%'),('incorrect','25.0%'),('unanswered','16.7%')]:
            expect(month.locator(f'.history-outcome[data-kind="{kind}"] .history-outcome-percent')).to_have_text(value)
        expect(month.locator(".history-unknown")).to_contain_text("1 solved with no recorded result")
        skipped=page.locator('[data-month="2020-11"]')
        expect(skipped.locator('.history-outcome[data-kind="unanswered"] .history-outcome-value')).to_have_text("1")
        expect(skipped.locator('.history-outcome[data-kind="accuracy"] .history-outcome-value')).to_have_text("—")
        assert month.locator(".history-outcome-grid").evaluate("e=>e.scrollWidth<=e.clientWidth+2")
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")
    finally:
        page.evaluate("""raw=>{if(raw===null)localStorage.removeItem(routineKey);else localStorage.setItem(routineKey,raw);document.dispatchEvent(new CustomEvent('study-progress-change'))}""",backup)
        year.select_option(old_year)
        if not was_open:
            disclosure.locator(":scope > summary").click()
    print("Monthly history: deduplicated counts, weighted accuracy, skips, unknown grades and responsive fit passed",flush=True)

def verify_ambient_cards(page,selector,count,distinct=True):
    cards=page.locator(selector)
    expect(cards).to_have_count(count)
    # Verify neutral paper surfaces, a single accent for the continue action, and no clipped layout.
    for theme in ("light","dark"):
        previous=page.evaluate("SarkariPeThemes.get().preference")
        try:
            page.evaluate("theme=>SarkariPeThemes.set(theme==='dark'?'midnight':'sky')",theme)
            # Read the settled styles; theme changes may be delivered across a render frame.
            page.wait_for_timeout(200)
            styles=cards.evaluate_all("""els=>{const probe=document.createElement('span');document.body.append(probe);probe.style.backgroundColor='var(--paper)';const paper=getComputedStyle(probe).backgroundColor;probe.style.backgroundColor='var(--accent-bg)';const accent=getComputedStyle(probe).backgroundColor;probe.remove();return els.map(e=>{const s=getComputedStyle(e);const primary=e.dataset.actionKind==='continue'||(e.classList.contains('primary-daily')&&!e.closest('.daily-actions').querySelector('[data-action-kind=continue]'));return {kind:e.dataset.actionKind||e.dataset.kind||e.dataset.category||e.dataset.period||'',border:parseFloat(s.borderTopWidth),image:s.backgroundImage,background:s.backgroundColor,expected:primary?accent:paper,tint:s.getPropertyValue('--surface-tint').trim()}})}""")
            assert all(s["border"]<=1 and s["image"]=="none" and s["background"]==s["expected"] for s in styles), (selector,theme,styles)
            assert not distinct or len({s["tint"] for s in styles})==len(styles), (selector,theme,styles)
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")
        finally:
            page.evaluate("preference=>SarkariPeThemes.set(preference)",previous)

def verify_video_row_geometry(row):
    icon=row.locator(".video-watch-link > .youtube-play-icon")
    title=row.locator(".video-watch-link > .video-watch-title")
    expect(icon).to_have_count(1)
    expect(title).to_be_visible()
    assert title.inner_text().strip()
    ib,tb,wb=icon.bounding_box(),title.bounding_box(),row.locator(".video-watch-link").bounding_box()
    assert 18<=ib["width"]<=22 and 12<=ib["height"]<=16, (ib,tb,wb)
    assert tb["width"]>20 and tb["x"]>=ib["x"]+ib["width"], (ib,tb,wb)
    assert tb["x"]+tb["width"]<=wb["x"]+wb["width"]+2, (ib,tb,wb)
    done=row.locator(".video-done-toggle")
    assert done.bounding_box()["height"]>=44
    assert 20<=done.locator(".video-done-face").bounding_box()["height"]<35
    labels=row.locator(".video-item-labels")
    lb=labels.bounding_box()
    assert 0<=lb["y"]-(tb["y"]+tb["height"])<=5,(lb,tb)
    provider=row.evaluate("e=>verifiedVideoProvider({id:e.querySelector('.video-done-toggle').dataset.videoDone})")
    badge=labels.locator("[data-kind=video-coaching]")
    if provider: expect(badge).to_have_text(provider)
    else: expect(badge).to_have_count(0)
    assert "title match" not in labels.inner_text().lower()
    assert row.evaluate("e=>e.scrollWidth<=e.clientWidth+2"),row.evaluate("""e=>({scroll:e.scrollWidth,client:e.clientWidth,box:e.getBoundingClientRect().toJSON(),children:[...e.querySelectorAll('*')].map(x=>({class:x.className,box:x.getBoundingClientRect().toJSON(),scroll:x.scrollWidth,client:x.clientWidth}))})""")

def verify_compact_theory_card(page):
    notes=page.locator("#reader-theory-notes")
    expect(notes).not_to_have_attribute("open","")
    notes.locator(":scope > summary").click()
    card=page.locator("#content .tracked-resource-card[data-resource-kind=theory]").filter(has=page.locator('a[href*="/day-01-complete-respiratory-anatomy-physiology-"]'))
    expect(card).to_have_count(1)
    expect(card.locator(".resource-question-count [data-role=theory-count]")).to_have_text("1 theory topic")
    expect(card.locator(".file-card [data-role=type][data-kind=theory]")).to_have_count(0)
    expect(card.locator(".resource-question-count [data-kind=video-theory]")).to_be_visible()
    expect(card.locator(".resource-question-count [data-kind=video-mcq]")).to_be_visible()
    expect(card.locator(".tracked-resource-status [data-role=status]")).to_have_text("Not started")
    expect(card.locator(".tracked-resource-line")).to_contain_text("0 / 1 topic done")
    expect(card.locator(".tracked-resource-line strong")).to_have_text("0%")
    expect(card.locator("progress")).to_have_attribute("value","0")
    expect(card.locator(".completion-reset")).to_have_count(0)
    assert card.locator(".completion-check").bounding_box()["height"]>=44
    assert card.evaluate("e=>e.scrollWidth<=e.clientWidth+2")
    print(f"Compact theory card at {page.viewport_size['width']}px: {card.bounding_box()['height']:.1f}px, one inventory count and one progress status",flush=True)
    notes.locator(":scope > summary").click()
    expect(card).to_be_hidden()

def verify_compact_challenges(page):
    # Shared brand and desktop greeting/goal/streak must occupy the same
    # genuine row at wide widths; preserve mobile's existing stacked order.
    expect(page.locator("#home .hero-exam-category")).to_contain_text("NORCET · STAFF NURSE")
    expect(page.locator("#home .hero-exam-category")).not_to_contain_text("HPRCA")
    brand=page.locator(".topbar .brand")
    assert brand.evaluate("e=>parseFloat(getComputedStyle(e).fontSize)") >= (18 if page.viewport_size["width"]>700 else 15)
    assert brand.locator(".brand-accent").evaluate("e=>getComputedStyle(e).color===(document.documentElement.dataset.theme==='dark'?'rgb(196, 181, 253)':'rgb(109, 40, 217)')")
    primary=page.locator("#home .hero-actions .cta")
    assert primary.evaluate("e=>{const s=getComputedStyle(e,'::before');return e.getBoundingClientRect().height>=44&&getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'&&s.top==='6px'&&s.bottom==='6px'}")
    daily=page.locator("#daily-study")
    expect(daily.locator(".study-streak")).to_be_visible(timeout=30000)
    if page.viewport_size["width"]>=1100:
        assert daily.evaluate("""e=>{const r=[...e.querySelectorAll(':scope > .daily-header,:scope > .daily-progress,:scope > .study-streak')].map(x=>x.getBoundingClientRect());return r.length===3&&r.every(x=>x.width>0&&x.height>0)&&Math.max(...r.map(x=>x.top))-Math.min(...r.map(x=>x.top))<=3&&r[0].right<=r[1].left+2&&r[1].right<=r[2].left+2}"""), "Daily Study desktop header/goal/streak must share one aligned row"
        expect(page.locator("#master-series-nav > svg")).to_be_hidden()
        assert page.locator("#master-series-nav").evaluate("e=>getComputedStyle(e,'::before').maskImage!=='none'")
        expect(page.locator("#progress-link > svg")).to_be_visible()
    expect(page.locator("#home .home-community-links")).to_have_count(0)
    expect(page.locator("#home a[href='https://t.me/sarkaripenursing'], #home a[href='https://instagram.com/justmockai.nursing']")).to_have_count(0)
    telegram=page.locator("footer a[href='https://t.me/sarkaripenursing']")
    expect(telegram).to_have_attribute("href","https://t.me/sarkaripenursing")
    expect(telegram).to_be_visible()
    instagram=page.locator("footer a[href='https://instagram.com/justmockai.nursing']")
    expect(instagram).to_have_attribute("href","https://instagram.com/justmockai.nursing")
    expect(instagram).to_be_visible()
    expect(instagram.locator("svg")).to_have_attribute("aria-hidden","true")
    expect(page.locator("footer .site-community-links a")).to_have_count(2)
    insights=page.locator("#chapter-insights-panel")
    weekly=page.locator("#weekly-challenge-panel")
    history=page.locator("#full-syllabus-history-panel")
    for panel in (insights,weekly,history):
        expect(panel.locator(":scope > summary")).to_be_visible(timeout=30000)
        expect(panel).not_to_have_attribute("open","")
        expect(panel.locator(":scope > .study-panel-body")).to_be_hidden()
        assert panel.locator(":scope > summary").bounding_box()["height"]>=44
    insights.locator(":scope > summary").click()
    weekly.locator(":scope > summary").click()
    expect(insights.locator(".learning-actions > a")).to_be_visible(timeout=30000)
    expect(insights.locator(".learning-actions > button")).to_be_visible()
    expect(weekly.locator(".panel-text-link")).to_be_visible(timeout=30000)
    assert insights.locator(".learning-actions > *").evaluate_all("els=>els.every(e=>e.getBoundingClientRect().height>=44 && e.scrollWidth<=e.clientWidth+2)")
    assert weekly.locator(".panel-text-link").bounding_box()["height"]>=44
    # All three plain primary links use the actual Daily Challenge face, not a
    # hard-coded independent color, and keep the accessible 44px hit box.
    action_ref=insights.locator(".learning-actions > a")
    face=lambda loc: loc.evaluate("e=>{const s=getComputedStyle(e,'::before'),a=getComputedStyle(e);return [s.backgroundColor,s.borderRadius,s.top,s.bottom,a.fontSize,a.fontWeight,a.lineHeight]}")
    reference_face=face(action_ref)
    assert reference_face[2:4]==['6px','6px'], 'Ordinary actions must draw a compact 32px face inside a 44px hit area'
    for action in (weekly.locator(".panel-text-link"),page.locator("#recent-panel .personal-preview-link")):
        expect(action).to_be_visible()
        assert action.bounding_box()["height"]>=44 and face(action)==reference_face
    saved=page.locator("#saved-panel")
    saved_was_open=saved.get_attribute("open") is not None
    if not saved_was_open:
        saved.locator(":scope > summary").click()
    saved_action=saved.locator(".personal-preview-link")
    expect(saved_action).to_be_visible()
    assert saved_action.bounding_box()["height"]>=44 and face(saved_action)==reference_face
    if not saved_was_open:
        saved.locator(":scope > summary").click()
    expect(weekly).to_contain_text("Shared national leaderboard and percentile are not available yet.")
    expect(weekly).to_contain_text("Personal results stay on this browser.")
    method=insights.locator(".learning-method")
    expect(method.locator(":scope > summary")).to_be_visible()
    assert method.locator(":scope > summary").bounding_box()["height"]>=44
    expect(method).not_to_have_attribute("open","")
    width=page.viewport_size["width"]
    if width>600:
        assert insights.locator(".learning-actions").evaluate("e=>{const [a,b]=[...e.children].map(x=>x.getBoundingClientRect());return Math.abs(a.top+a.height/2-b.top-b.height/2)<=3&&a.right<=b.left+2}")
    # Expanded fresh fixtures remain compact; both features are discoverable.
    ih,wh=insights.bounding_box()["height"],weekly.bounding_box()["height"]
    print(f"Compact Home challenges at {width}px: insights {ih:.1f}px; weekly {wh:.1f}px",flush=True)
    assert ih <= (350 if width>600 else 450), ih
    assert wh <= (260 if width>600 else 340), wh
    method.locator(":scope > summary").click()
    expect(method.locator("p")).to_be_visible()
    expect(method.locator("p")).to_contain_text("five checked questions and less than 60% accuracy")
    method.locator(":scope > summary").click()
    expect(method.locator("p")).to_be_hidden()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")

    insights.locator(":scope > summary").click()
    weekly.locator(":scope > summary").click()
    history.locator(":scope > summary").click()
    expect(history.locator(".learning-card").first).to_be_visible()
    expect(history).to_contain_text("No completed full-syllabus mocks yet.")
    assert history.locator(".panel-text-link").bounding_box()["height"]>=44
    assert face(history.locator(".panel-text-link"))==reference_face
    history.locator(":scope > summary").click()
    page.evaluate("window.scrollTo(0,0)")

def verify_daily_palette(page):
    cards=page.locator("#daily-study .daily-action")
    assert cards.evaluate_all("""els=>els.every(a=>{const u=new URL(a.href),source=SarkariPeStudyRoutes.sourceFromURL(u),kind=a.dataset.actionKind;if(kind==='revision'&&a.getAttribute('href')==='./?saved=1')return u.href===new URL('./?saved=1',document.baseURI).href&&u.search==='?saved=1'&&!u.hash&&source===null&&a.textContent.includes('No revision due today');return !u.pathname.includes('&')&&!!SarkariPeStudyRoutes.nativeRoute(u.pathname)&&u.searchParams.size===1&&!u.hash&&u.searchParams.get('session')===({continue:'remaining',quick:'quick',revision:'review',mistakes:'mistakes'})[kind]&&source?.startsWith('Chapters/')})""")
    verify_ambient_cards(page,"#daily-study .daily-action",cards.count())
    for theme in ("light","dark"):
        previous=page.evaluate("SarkariPeThemes.get().preference")
        try:
            page.evaluate("theme=>SarkariPeThemes.set(theme==='dark'?'midnight':'sky')",theme)
            assert cards.evaluate_all("""els=>els.every(e=>{const c={quick:'violet',revision:'amber',mistakes:'rose',continue:'green'}[e.dataset.actionKind];const s=getComputedStyle(e);return c&&s.getPropertyValue('--surface-edge').trim()===s.getPropertyValue('--edge-'+c).trim()&&e.scrollWidth<=e.clientWidth+2&&e.getBoundingClientRect().height>=44})""")
            if page.viewport_size["width"]<=600:
                assert cards.evaluate_all("els=>els.every((e,i)=>i===0||e.getBoundingClientRect().top>=els[i-1].getBoundingClientRect().bottom-1)")
        finally:
            page.evaluate("preference=>SarkariPeThemes.set(preference)",previous)

def verify_inventory_donut(page):
    donut=page.locator(".inventory-donut")
    expect(donut).to_be_visible()
    expect(page.locator(".inventory-distribution")).to_have_count(0)
    assert donut.evaluate("""e=>{const r=e.getBoundingClientRect();const sum=[...document.querySelectorAll('.inventory-tile-count')].reduce((n,x)=>n+Number(x.textContent.replace(/,/g,'')),0);return Math.abs(r.width-r.height)<2&&Number(e.querySelector('.inventory-donut-center strong').textContent.replace(/,/g,''))===sum&&e.querySelector('.inventory-donut-center').scrollWidth<=e.querySelector('.inventory-donut-center').clientWidth+2&&(sum?getComputedStyle(e).backgroundImage.includes('conic-gradient'):e.dataset.empty==='true'&&getComputedStyle(e).backgroundImage==='none')}""")
    assert page.evaluate("""async()=>{const d=await getMetrics(),id=document.querySelector('#progress-chapter').value,rows=d.chapters.filter(c=>!id||c.id===id).flatMap(c=>c.records),seen=new Set(),expected=[];for(const kinds of [['mcq','imported','embedded'],['mock'],['pyq']]){const old=seen.size;for(const r of rows.filter(r=>kinds.includes(r.category)))for(const k of r.questionKeys)seen.add(k);expected.push(seen.size-old)}const displayed=[...document.querySelectorAll('.inventory-tile-count')].map(x=>Number(x.textContent.replace(/,/g,'')));const expectedUnscored=rows.reduce((n,r)=>n+Math.max(0,r.slots-r.scoreable),0);const note=document.querySelector('.inventory-unscored');return expected.join()===displayed.join()&&(expectedUnscored?note?.textContent.startsWith(expectedUnscored.toLocaleString('en-IN')+' '):!note)}""")
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")

def verify_video_folders(page):
    verify_inventory_donut(page)
    # Exercise zero inventory even if every real chapter has questions. Restore the
    # in-memory fixture immediately; never change learner storage or source data.
    page.evaluate("""async()=>{const d=await getMetrics();window.__donutTotals=d.chapters.map(c=>[c,c.records]);for(const c of d.chapters)c.records=[];document.querySelector('#progress-chapter').dispatchEvent(new Event('change'))}""")
    try:
        expect(page.locator(".inventory-donut")).to_have_attribute("data-empty","true")
        expect(page.locator(".progress-inventory .inventory-donut-center strong")).to_have_text("0")
        expect(page.locator(".inventory-donut")).to_have_attribute("aria-label","No available questions")
        verify_inventory_donut(page)
    finally:
        page.evaluate("""()=>{for(const [c,t] of window.__donutTotals)c.records=t;delete window.__donutTotals;document.querySelector('#progress-chapter').dispatchEvent(new Event('change'))}""")
    verify_inventory_donut(page)
    verify_ambient_cards(page,".progress-video-summary .video-library-tile",3)
    verify_ambient_cards(page,".progress-inventory .inventory-tile",3)
    expect(page.locator(".progress-video-summary .video-library-tile")).to_have_count(3)
    assert page.locator(".progress-video-summary .video-library-tile").evaluate_all("els=>els.map(e=>e.dataset.kind).join() === 'theory,mcq,pyq'")
    assert page.locator(".video-library-total strong").evaluate("e=>Number(e.textContent.replace(/,/g,''))>0")
    assert page.locator(".video-library-tile strong").evaluate_all("els=>els.every(e=>Number.isFinite(Number(e.textContent.replace(/,/g,''))))")
    # Video-only view does not modify any completion marks or question inventory.
    toggle=page.locator("#progress-filter-toggle")
    originally_open=toggle.get_attribute("aria-expanded")=="true"
    if not originally_open: toggle.click()
    page.locator("#progress-kind").select_option("videos")
    toggle.click()
    card=page.locator('.completion-chapter[data-chapter="Nursing-Foundations"]')
    if card.get_attribute("open") is None:
        card.locator(":scope > summary").click()
    for kind in ("theory","mcq","pyq"):
        group=card.locator(f'.completion-category[data-kind="{kind}"]')
        verify_ambient_cards(page,f'.completion-chapter[data-chapter="Nursing-Foundations"] .completion-category[data-kind="{kind}"]',1)
        assert group.evaluate("e=>{const s=getComputedStyle(e),key={theory:'blue',mcq:'violet',pyq:'amber'}[e.dataset.kind];return s.getPropertyValue('--surface-edge').trim()===s.getPropertyValue('--edge-'+key).trim()}")
        video_count=page.evaluate("async kind=>{const d=await getMetrics();return new Set(d.videoCatalog['Nursing-Foundations'].filter(v=>v.kind===kind).map(v=>v.id)).size}",kind)
        count_label={"theory":"YouTube theory lecture","mcq":"YouTube MCQ practice video","pyq":"YouTube PYQ discussion video"}[kind]
        expect(group.locator(":scope > summary .section-count-title .study-tag")).to_have_count(0)
        expect(group.locator(":scope > summary .section-count-title strong")).to_be_visible()
        expect(group.locator(":scope > summary .section-video-count")).to_have_attribute("aria-label",f"{video_count} {count_label}{'s' if video_count!=1 else ''}")
        expect(group.locator(":scope > summary .section-video-count")).to_contain_text(f"{video_count} video")
        expect(group.locator(":scope > summary .section-video-count .youtube-play-icon")).to_be_visible()
        assert group.locator(":scope > summary").evaluate("""e=>{const title=e.querySelector('.section-count-title').getBoundingClientRect(),counts=e.querySelector('.section-count-inventory').getBoundingClientRect();return window.innerWidth<=600?counts.top>=title.bottom-2&&e.scrollWidth<=e.clientWidth+2:counts.left>=title.right-2&&Math.abs(title.top-counts.top)<Math.max(title.height,counts.height)&&e.getBoundingClientRect().height<=100}"""),"Section labels and counts must fit in a compact side-by-side row"

        expect(group.locator(":scope > summary .section-video-status")).to_have_text(f"0 / {video_count} videos done")

        if group.get_attribute("open") is None:
            group.locator(":scope > summary").click()
        assert group.evaluate("e=>parseFloat(getComputedStyle(e).borderInlineStartWidth)===3")
        folder=group.locator(f'.progress-video-folder[data-video-kind="{kind}"]')
        expect(folder).to_be_visible()
        assert folder.evaluate("e=>parseFloat(getComputedStyle(e).borderInlineStartWidth)===2")
        expect(folder.locator(":scope > summary .youtube-play-icon")).to_be_visible()
        expect(folder.locator(":scope > summary .video-chevron")).to_be_visible()
        if page.viewport_size["width"]<=600:
            assert folder.locator(":scope > summary strong").evaluate("e=>e.getBoundingClientRect().width>=70&&getComputedStyle(e).wordBreak==='normal'")
            assert group.locator(":scope > summary .section-video-count").evaluate("e=>getComputedStyle(e.lastElementChild).whiteSpace==='nowrap'")
        expect(folder.locator(":scope > summary strong")).to_have_text({"theory":"YouTube video lectures","mcq":"MCQ practice videos","pyq":"PYQ discussion videos"}[kind])
        expect(folder.locator(f':scope > summary .study-tag[data-kind="video-{kind}"]')).to_have_count(0)
        folder.locator(":scope > summary").click()
        topic=folder.locator(".progress-video-topic").first
        expect(topic).to_be_visible()
        topic.locator(":scope > summary").click()
        expect(topic.locator(".progress-video-item a[href^='https://www.youtube.com/watch?v=']").first).to_be_visible()
        assert folder.locator(".progress-video-item").count()>0
        expect(topic.locator(".video-watch-link .youtube-play-icon").first).to_be_visible()
        row=topic.locator(".progress-video-item").first
        done=row.locator(".video-done-toggle")
        expect(done).to_be_visible()
        expect(done).to_have_attribute("aria-pressed","false")
        vid=done.get_attribute("data-video-done")
        if kind=="theory":
            assert page.evaluate("""async()=>{const d=await getMetrics(),all=Object.values(d.videoCatalog).flat(),practice=new Set(all.filter(v=>v.kind!=='theory').map(v=>v.id));return all.every(v=>v.kind!=='theory'||!practice.has(v.id))}""")
            watch=row.locator(".video-watch-link")
            title=watch.locator(".video-watch-title").text_content()
            # Exercise the real click handler, but avoid opening an external tab in CI.
            watch.evaluate("e=>{e.addEventListener('click',x=>x.preventDefault(),{once:true});e.click()}")
            home=page.context.new_page()
            home.goto(page.url.split("?")[0])
            expect(home.locator("#video-resume-panel")).to_be_visible()
            expect(home.locator("#video-resume-panel > summary .youtube-play-icon")).to_be_visible()
            expect(home.locator("#video-resume-panel")).not_to_have_attribute("open","")
            expect(home.locator("#home-video-resume")).to_be_hidden()
            home.locator("#video-resume-panel > summary").click()
            expect(home.locator("#home-video-resume .video-watch-link")).to_be_visible()
            expect(home.locator("#home-video-resume .video-watch-link")).to_contain_text(title)
            expect(home.locator("#home-video-resume .video-watch-link")).to_have_attribute("href","https://www.youtube.com/watch?v="+vid)
            assert home.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")
            home.reload()
            expect(home.locator("#video-resume-panel")).not_to_have_attribute("open","")
            home.locator("#video-resume-panel > summary").click()
            expect(home.locator("#home-video-resume .video-watch-link")).to_contain_text(title)
            home.locator("#home-video-resume .video-done-toggle").click()
            expect(home.locator("#home-video-resume .video-watch-link")).to_have_count(0)
            page.evaluate("id=>setVideoDone(id,false)",vid)
            expect(done).to_have_attribute("aria-pressed","false")
            home.close()
            page.evaluate("localStorage.removeItem('nursing-video-recent-v1')")

        height=row.bounding_box()["height"]
        assert done.bounding_box()["height"]>=43
        assert row.evaluate("e=>Math.abs(e.querySelector('.video-watch-link').getBoundingClientRect().top-e.querySelector('.video-done-toggle').getBoundingClientRect().top)<e.querySelector('.video-watch-link').getBoundingClientRect().height")
        saved_before=page.evaluate("()=>Object.fromEntries(Object.entries(localStorage).filter(([k])=>k!=='nursing-video-done-v1'))")
        video_status=page.locator(".progress-video-summary .video-overall-status")
        completed_before=int(video_status.get_attribute("data-video-completed"))
        folder_status=folder.locator(":scope > summary [data-video-progress]")
        topic_status=topic.locator(":scope > summary [data-video-progress]")
        folder_before=int(folder_status.get_attribute("data-video-completed"))
        topic_before=int(topic_status.get_attribute("data-video-completed"))
        metrics_page=page.context.new_page()
        metrics_page.goto(page.url.split("?")[0]+"?metrics=1&chapter=Nursing-Foundations")
        tile=metrics_page.locator("#metrics-totals [data-category=videos]")
        expect(tile).to_be_visible(timeout=30000)
        metric_status=tile.locator(".video-overall-status")
        expect(metric_status).to_have_attribute("data-video-total",str(page.evaluate("async()=>new Set((await getMetrics()).videoCatalog['Nursing-Foundations'].map(v=>v.id)).size")))
        metric_before=int(metric_status.get_attribute("data-video-completed"))
        expect(tile.get_by_role("link",name="All videos")).to_have_attribute("href","./nursing/nursing-foundations/#chapter-videos")
        if metric_before==0: expect(tile.locator("[data-pending-videos]")).to_be_hidden()
        expect(tile.locator("[data-pending-videos]")).to_have_attribute("href","./nursing/nursing-foundations/?videoStatus=pending#chapter-videos")
        chapter_panel=metrics_page.locator("#metrics-video-chapters")
        expect(chapter_panel).to_be_visible()
        assert chapter_panel.get_attribute("open") is None
        chapter_panel.locator(":scope > summary").click()
        chapter_row=chapter_panel.locator('.chapter-video-row[data-chapter="Nursing-Foundations"]')
        expect(chapter_panel.locator(".chapter-video-row")).to_have_count(1)
        chapter_status=chapter_row.locator(".chapter-video-status")
        expect(chapter_status).to_have_attribute("data-video-total",metric_status.get_attribute("data-video-total"))
        expect(chapter_status).to_have_attribute("data-video-completed",str(metric_before))
        expect(chapter_row.locator("[data-pending-videos]")).to_have_attribute("href","./nursing/nursing-foundations/?videoStatus=pending#chapter-videos")
        assert metrics_page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")
        done.click()
        expect(video_status).to_have_attribute("data-video-completed",str(completed_before+1))
        expect(folder_status).to_have_attribute("data-video-completed",str(folder_before+1))
        expect(topic_status).to_have_attribute("data-video-completed",str(topic_before+1))
        expect(metric_status).to_have_attribute("data-video-completed",str(metric_before+1))
        expect(chapter_status).to_have_attribute("data-video-completed",str(metric_before+1))
        if metric_before+1<int(metric_status.get_attribute("data-video-total")): expect(tile.locator("[data-pending-videos]")).to_be_visible()
        expect(chapter_status).to_have_text(metric_status.inner_text())
        expect(done).to_have_attribute("aria-pressed","true")
        assert page.evaluate("id=>JSON.parse(localStorage.getItem('nursing-video-done-v1')).includes(id)",vid)
        assert abs(row.bounding_box()["height"]-height)<2
        # A new page in the same browser restores the saved video state.
        if kind=="theory":
            other=page.context.new_page()
            other.goto(page.url)
            # The scoped legacy Progress URL now resolves to its canonical chapter video chooser.
            expect(other.locator("#chapter-videos")).to_be_visible(timeout=30000)
            assert urlsplit(other.url).path=="/nursing/nursing-foundations/"
            theory_tile=other.locator('#chapter-videos a[data-video-kind="theory"]')
            expect(theory_tile).to_be_visible(timeout=30000)
            assert theory_tile.bounding_box()['height']>=44
            no_overflow(other)
            theory_tile.click()
            expect(other.locator("#reader-concept-videos")).to_be_visible(timeout=30000)
            expect(other.locator(f'button[data-video-done="{vid}"]')).to_have_attribute("aria-pressed","true")
            assert other.evaluate("id=>loadVideoDone().has(id)",vid)
            # Restore synthetic reader navigation bookkeeping only.
            other.evaluate("before=>{for(const k of ['nursing-last','nursing-recent-v1']){if(Object.hasOwn(before,k))localStorage.setItem(k,before[k]);else localStorage.removeItem(k)}}",saved_before)
            other.close()
        done.click()
        expect(video_status).to_have_attribute("data-video-completed",str(completed_before))
        expect(folder_status).to_have_attribute("data-video-completed",str(folder_before))
        expect(topic_status).to_have_attribute("data-video-completed",str(topic_before))
        expect(metric_status).to_have_attribute("data-video-completed",str(metric_before))
        expect(chapter_status).to_have_attribute("data-video-completed",str(metric_before))
        if kind=="theory":
            # Pending shortcut disappears only when all exact linked IDs are done,
            # and returns after the original saved state is restored.
            pending_fixture=metrics_page.evaluate("""()=>{const old=localStorage.getItem(videoDoneKey),done=loadVideoDone();for(const v of studyInventory.videoCatalog['Nursing-Foundations'])if(validVideoId(v.id))done.add(v.id);storage(videoDoneKey,JSON.stringify([...done]));refreshVideoDone();return old}""")
            try:
                expect(tile.locator("[data-pending-videos]")).to_be_hidden()
                expect(chapter_row.locator("[data-pending-videos]")).to_be_hidden()
            finally:
                metrics_page.evaluate("""old=>{if(old===null)localStorage.removeItem(videoDoneKey);else localStorage.setItem(videoDoneKey,old);refreshVideoDone()}""",pending_fixture)
            if metric_before: expect(tile.locator("[data-pending-videos]")).to_be_visible()
            else: expect(tile.locator("[data-pending-videos]")).to_be_hidden()
            expect(chapter_row.locator("[data-pending-videos]")).to_be_visible()
            # Both global and chapter-specific links must follow the current Metrics scope.
            metrics_page.evaluate("()=>{const s=document.querySelector('#metrics-chapter');s.value='';s.dispatchEvent(new Event('change'))}")
            expect(tile.locator("[data-pending-videos]")).to_have_attribute("href","./?progress=1&kind=videos&videoStatus=pending")
            expect(chapter_panel.locator(".chapter-video-row")).to_have_count(metrics_page.evaluate("async()=> (await getMetrics()).chapters.length"))
            metrics_page.evaluate("()=>{const s=document.querySelector('#metrics-chapter');s.value='Nursing-Foundations';s.dispatchEvent(new Event('change'))}")
            expect(tile.locator("[data-pending-videos]")).to_have_attribute("href","./nursing/nursing-foundations/?videoStatus=pending#chapter-videos")
            expect(chapter_panel.locator(".chapter-video-row")).to_have_count(1)
            storage_before_link=metrics_page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")
            # When every video is pending the quick link is intentionally hidden; the chapter row still exposes the same pending filter.
            (tile.locator("[data-pending-videos]") if metric_before else chapter_row.locator("[data-pending-videos]")).click()
            expect(metrics_page.locator("#chapter-videos")).to_be_visible(timeout=30000)
            assert urlsplit(metrics_page.url).path=="/nursing/nursing-foundations/" and urlsplit(metrics_page.url).query=="videoStatus=pending"
            assert metrics_page.locator("#chapter-videos a[href]").evaluate_all("els=>els.every(a=>a.href.includes('/study/')&&new URL(a.href).searchParams.get('videoStatus')==='pending')")
            expected_pending=metrics_page.evaluate("async()=>{const d=await getMetrics();return videoCompletionMetrics(d.videoCatalog['Nursing-Foundations'],loadVideoDone()).pending}")
            assert expected_pending>0
            assert metrics_page.locator("#chapter-videos a[href]").count()>0
            expected_kinds=metrics_page.evaluate("""async()=>{const d=await getMetrics(),v=d.videoCatalog['Nursing-Foundations'],done=loadVideoDone();return Object.fromEntries(['theory','mcq','pyq'].map(k=>[k,videoCompletionMetrics(v,done,k).pending]).filter(([,count])=>count>0))}""")
            actual_kinds=metrics_page.locator("#chapter-videos [data-video-kind]").evaluate_all("els=>Object.fromEntries(els.map(a=>[a.dataset.videoKind,Number(a.querySelector('[data-video-total]').dataset.videoTotal)]))")
            assert actual_kinds==expected_kinds
            nav_keys={"nursing-last","nursing-recent-v1"}
            assert {k:v for k,v in metrics_page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))").items() if k not in nav_keys}=={k:v for k,v in storage_before_link.items() if k not in nav_keys}
            metrics_page.goto(page.url.split("?")[0]+"?metrics=1&chapter=Nursing-Foundations")
            expect(chapter_panel).to_be_visible(timeout=30000)
            chapter_panel.locator(":scope > summary").click()
            chapter_row.locator("[data-pending-videos]").click()
            expect(metrics_page.locator("#chapter-videos")).to_be_visible(timeout=30000)
            assert urlsplit(metrics_page.url).path=="/nursing/nursing-foundations/" and urlsplit(metrics_page.url).query=="videoStatus=pending"
            assert {k:v for k,v in metrics_page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))").items() if k not in nav_keys}=={k:v for k,v in storage_before_link.items() if k not in nav_keys}
            # Revert only synthetic navigation bookkeeping so the enclosing video-state test retains its original exact baseline.
            metrics_page.evaluate("before=>{for(const k of ['nursing-last','nursing-recent-v1']){if(Object.hasOwn(before,k))localStorage.setItem(k,before[k]);else localStorage.removeItem(k)}}",storage_before_link)
        metrics_page.close()
        expect(done).to_have_attribute("aria-pressed","false")
        assert not page.evaluate("id=>JSON.parse(localStorage.getItem('nursing-video-done-v1')).includes(id)",vid)
        assert page.evaluate("()=>Object.fromEntries(Object.entries(localStorage).filter(([k])=>k!=='nursing-video-done-v1'))")==saved_before

        expect(topic.locator(f'.video-item-labels .study-tag[data-kind="video-{kind}"]').first).to_be_visible()
        verify_video_row_geometry(topic.locator(".progress-video-item").first)
        expect(folder.locator('a[href*="youtube.com/results"]')).to_have_count(0)
        expect(folder.locator(".progress-video-discovery,.video-evidence-note")).to_have_count(0)
        expect(folder.get_by_text("Existing topic-linked reference",exact=False)).to_have_count(0)
        expect(group.locator(".completion-resource")).to_have_count(0)
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")
    toggle.click()
    # Status filters operate on unique video IDs, not question completion.
    original_chapter=page.locator("#progress-chapter").input_value()
    page.locator("#progress-chapter").select_option("Nursing-Foundations")
    total=page.evaluate("async()=>new Set((await getMetrics()).videoCatalog['Nursing-Foundations'].map(v=>v.id)).size")
    expect(page.locator("#progress-status")).to_have_text(f"{total} linked videos")
    page.locator("#progress-filter").select_option("done")
    expect(page.locator("#progress-status")).to_have_text("0 linked videos")
    expect(page.get_by_text("No matching videos.",exact=True)).to_be_visible()
    other=page.context.new_page()
    other.goto(page.url.split("?")[0]+"?metrics=1&chapter=Nursing-Foundations")
    expect(other.locator("#metrics-totals [data-category=videos]")).to_be_visible(timeout=30000)
    other.evaluate("id=>setVideoDone(id,true)",vid)
    expect(page.locator("#progress-status")).to_have_text("1 linked videos")
    page.locator("#progress-filter").select_option("pending")
    expect(page.locator("#progress-status")).to_have_text(f"{total-1} linked videos")
    other.evaluate("id=>setVideoDone(id,false)",vid)
    expect(page.locator("#progress-status")).to_have_text(f"{total} linked videos")
    other.close()
    # URL-backed video preferences survive reload and do not touch learner storage.
    saved_storage=page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")
    assert "kind=videos" in page.url and "videoStatus=pending" in page.url and "chapter=Nursing-Foundations" in page.url
    restored=page.context.new_page()
    restored.goto(page.url)
    expect(restored.locator("#chapter-videos")).to_be_visible(timeout=30000)
    assert urlsplit(restored.url).path=="/nursing/nursing-foundations/" and urlsplit(restored.url).query=="videoStatus=pending"
    expected_kinds=restored.evaluate("""async()=>{const d=await getMetrics(),v=d.videoCatalog['Nursing-Foundations'],done=loadVideoDone();return Object.fromEntries(['theory','mcq','pyq'].map(k=>[k,videoCompletionMetrics(v,done,k).pending]).filter(([,count])=>count>0))}""")
    actual_kinds=restored.locator("#chapter-videos [data-video-kind]").evaluate_all("els=>Object.fromEntries(els.map(a=>[a.dataset.videoKind,Number(a.querySelector('[data-video-total]').dataset.videoTotal)]))")
    assert actual_kinds==expected_kinds
    restored.reload()
    expect(restored.locator("#chapter-videos")).to_be_visible(timeout=30000)
    assert urlsplit(restored.url).query=="videoStatus=pending"
    nav_keys={"nursing-last","nursing-recent-v1"}
    assert {k:v for k,v in restored.evaluate("()=>Object.fromEntries(Object.entries(localStorage))").items() if k not in nav_keys}=={k:v for k,v in saved_storage.items() if k not in nav_keys}
    restored.evaluate("before=>{for(const k of ['nursing-last','nursing-recent-v1']){if(Object.hasOwn(before,k))localStorage.setItem(k,before[k]);else localStorage.removeItem(k)}}",saved_storage)
    restored.close()
    assert page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")==saved_storage
    page.locator("#progress-filter").select_option("")
    assert "videoStatus=all" in page.url
    page.locator("#progress-chapter").select_option(original_chapter)
    page.locator("#progress-kind").select_option("")
    expect(page.locator("#progress-filter option[value=active]")).to_have_text("In progress")
    assert "videoStatus=" not in page.url and "kind=videos" not in page.url
    if not originally_open: toggle.click()
    card=page.locator('.completion-chapter[data-chapter="Nursing-Foundations"]')
    if card.get_attribute("open") is None: card.locator(":scope > summary").click()
    group=card.locator('.completion-category[data-kind="mcq"]')
    if group.get_attribute("open") is None: group.locator(":scope > summary").click()
    expect(group.locator(":scope > .completion-resources > :first-child")).to_have_class("progress-video-folder")
    expect(group.locator(".video-resource-divider")).to_have_text("Practice questions")
    resource=group.locator(".completion-resource").first
    expect(resource.locator(".completion-resource-meta [data-role=status]")).to_be_visible()
    expect(resource.locator(".completion-resource-title .progress-inventory-label")).to_be_visible()
    expect(card.locator(":scope > summary [data-kind=priority-most]")).to_be_visible()
    expect(card.locator(":scope > summary [data-role=priority]")).to_have_text("Most important")
    assert page.evaluate("""()=>Object.keys(chapterStudyPriority).length===36&&Object.values(priorityNames).sort().join("|")==="Basic|Important|Most important|Very important" """)
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")
    # Reset the filter-driven lazy view after inspecting the mixed folder.
    # Subsequent tests must still verify genuinely unopened resource groups.
    if toggle.get_attribute("aria-expanded")!="true": toggle.click()
    page.locator("#progress-kind").select_option("videos")
    page.locator("#progress-kind").select_option("")
    if not originally_open: toggle.click()
    expect(page.locator(".completion-category[open]")).to_have_count(0)
    expect(page.locator(".completion-resource")).to_have_count(0)
    print("Polished YouTube folders, direct links, compact question cards and priority badges passed.",flush=True)

def verify_study_backup(browser):
    # Synthetic records only, in separate browser contexts like two independent origins.
    src=browser.new_context(viewport={"width":1440,"height":900},accept_downloads=True)
    dst=browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    try:
        page=src.new_page()
        page.goto(base+"study-backup.html")
        page.evaluate("""()=>{localStorage.setItem('nursing-marks-v1',JSON.stringify([{path:'Chapters/Respiratory-System/MCQs/Bank.md',stem:'Source bookmark'}]));localStorage.setItem('nursing-theme','dark');localStorage.setItem('sb-test-auth-token','SECRET');sessionStorage.setItem('nursing-weekly-shared-private-token-v1','PRIVATE')}""")
        with page.expect_download() as download:
            page.get_by_role("button",name="Download study backup").click()
        file=download.value.path()
        payload=json.loads(Path(file).read_text(encoding="utf-8"))
        assert [r["key"] for r in payload["entries"]]==["nursing-marks-v1","nursing-theme"]
        assert "SECRET" not in json.dumps(payload) and "PRIVATE" not in json.dumps(payload)
        target=dst.new_page()
        target.goto(base+"study-backup.html")
        target.evaluate("""()=>{localStorage.setItem('nursing-marks-v1',JSON.stringify([{path:'Chapters/Respiratory-System/MCQs/Bank.md',stem:'Target bookmark'}]));localStorage.setItem('nursing-theme','light')}""")
        target.locator("#backup-file").set_input_files(file)
        expect(target.locator("#backup-preview")).to_be_visible()
        expect(target.locator("#backup-conflicts")).to_be_visible()
        assert target.evaluate("JSON.parse(localStorage.getItem('nursing-marks-v1')).length")==1
        target.get_by_role("button",name="Import compatible records").click()
        expect(target.locator("#backup-status")).to_contain_text("compatible records imported")
        assert target.evaluate("JSON.parse(localStorage.getItem('nursing-marks-v1')).map(r=>r.stem)")==["Target bookmark","Source bookmark"]
        assert target.evaluate("localStorage.getItem('nursing-theme')")=="light"
        assert target.evaluate("localStorage.getItem('sb-test-auth-token')") is None
        assert page.evaluate("JSON.parse(localStorage.getItem('nursing-marks-v1')).length")==1
        assert target.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        print("Study backup: isolated download, private token exclusion, preview, compatible import, safe conflict and mobile fit passed.",flush=True)
    finally:
        dst.close()
        src.close()



def acknowledge_mock_completion(page,result_selector):
    completed=page.locator("dialog.exam-action-dialog[open]")
    expect(completed.get_by_role("heading",name="Test Completed",exact=True)).to_be_visible(timeout=30000)
    expect(page.locator(result_selector)).to_be_hidden()
    box=completed.bounding_box()
    assert box and box["x"]>=0 and box["width"]<=page.viewport_size["width"] and abs((box["x"]+box["width"]/2)-page.viewport_size["width"]/2)<=3
    assert box["y"]>=0 and box["height"]<=page.viewport_size["height"] and abs((box["y"]+box["height"]/2)-page.viewport_size["height"]/2)<=3
    no_overflow(page)
    completed.get_by_role("button",name="OK",exact=True).click()
    expect(completed).to_have_count(0)

def submit_full_mock(page,cancel_first=False,acknowledge=True):
    submit=page.get_by_role("button",name="Submit Test",exact=True)
    submit.click()
    prompt=page.locator("dialog.exam-action-dialog[open]")
    expect(prompt.get_by_role("heading",name="Submit Test?",exact=True)).to_be_visible()
    expect(prompt.get_by_role("button",name="Cancel",exact=True)).to_be_focused()
    if cancel_first:
        prompt.get_by_role("button",name="Cancel",exact=True).click()
        expect(prompt).to_have_count(0)
        expect(submit).to_be_focused()
        submit.click()
        expect(prompt).to_be_visible()
    prompt.get_by_role("button",name="Submit Test",exact=True).click()
    if acknowledge:
        acknowledge_mock_completion(page,"#results" if page.locator("#results").count() else "#ssc-mock-result")


def verify_result_share(page, score_text, mode, native=True):
    """Actual PNG export is user-activated, local, and leaves learner data unchanged."""
    card=page.locator('.result-share-card')
    expect(card).to_have_count(1)
    expect(card.locator('.result-share-panel')).to_be_hidden()
    before=page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")
    page.evaluate("""native=>{
      window.__shareDescriptors={share:Object.getOwnPropertyDescriptor(navigator,'share'),canShare:Object.getOwnPropertyDescriptor(navigator,'canShare')};
      window.__resultShareProbe={calls:0,cancel:true,files:[]};
      Object.defineProperty(navigator,'canShare',{configurable:true,value:payload=>native&&payload.files.length===1&&payload.files[0].type==='image/png'});
      Object.defineProperty(navigator,'share',{configurable:true,value:async payload=>{
        const probe=window.__resultShareProbe;probe.calls++;probe.files.push(...payload.files.map(f=>[f.name,f.type,f.size]));if(probe.cancel)throw new DOMException('Cancelled','AbortError');
      }});
    }""",native)
    card.get_by_role('button',name='Share result',exact=True).click()
    preview=card.locator('.result-share-preview')
    expect(preview).to_be_visible(timeout=10000)
    expect(preview).to_have_attribute('alt',re.compile(re.escape(score_text)))
    expect(preview).to_have_attribute('alt',re.compile(re.escape(mode)))
    expect(preview).to_have_attribute('alt',re.compile('www.justmockai.com'))
    assert preview.evaluate("async img=>{await img.decode();return img.naturalWidth===1080&&img.naturalHeight===1350&&img.src.startsWith('blob:')}")
    share=card.get_by_role('button',name='Share PNG',exact=True)
    if native:
        expect(share).to_be_visible()
        share.click()
        expect(card.locator('.result-share-status')).to_contain_text('Share cancelled')
        expect(card.get_by_role('link',name='Download PNG',exact=True)).to_be_visible()
        page.evaluate("()=>window.__resultShareProbe.cancel=false")
        share.click()
        expect(card.locator('.result-share-status')).to_have_text('Shared.')
        assert page.evaluate("()=>window.__resultShareProbe.calls===2&&window.__resultShareProbe.files.every(f=>f[0]==='justmockai-practice-result.png'&&f[1]==='image/png'&&f[2]>10000)")
    else:
        expect(card.locator('.result-share-native')).to_be_hidden()
        expect(card.locator('.result-share-status')).to_contain_text('Download it')
    with page.expect_download() as pending:
        card.get_by_role('link',name='Download PNG',exact=True).click()
    download=pending.value
    assert download.suggested_filename=='justmockai-practice-result.png'
    png=download.path().read_bytes()
    assert png[:8]==b'\x89PNG\r\n\x1a\n' and int.from_bytes(png[16:20],'big')==1080 and int.from_bytes(png[20:24],'big')==1350
    if native: assert page.evaluate("size=>window.__resultShareProbe.files.every(f=>f[2]===size)",len(png))
    no_overflow(page)
    card.get_by_role('button',name='Share result',exact=True).click()
    expect(card.locator('.result-share-panel')).to_be_hidden()
    assert before==page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))"),'Sharing a completed result must not write learner state'
    page.evaluate("""()=>{for(const key of ['share','canShare']){const old=window.__shareDescriptors[key];if(old)Object.defineProperty(navigator,key,old);else delete navigator[key]}delete window.__shareDescriptors;delete window.__resultShareProbe}""")


def verify_result_share_fixture(browser):
    # Only a synthetic local preview for boundary values, never an invented saved attempt.
    with browser.new_context(viewport={"width":320,"height":844},is_mobile=True,has_touch=True,reduced_motion="reduce") as context:
        page=context.new_page()
        page.goto(base+"norcet/mock-tests/",wait_until="domcontentloaded")
        expect(page.locator("#catalog .series-overview")).to_be_visible(timeout=30000)
        page.evaluate("""()=>{
          const host=document.createElement('section');host.id='result-share-synthetic';document.querySelector('main').prepend(host);
          const test={completed:false,title:'NORCET mock practice',mode:'flexible',score:0,maximum:160,expectedQuestions:160,correct:0,wrong:0,unanswered:160,durationMs:0};
          if(JustMockAIResultShare.mount(host,test)!==null)throw Error('Incomplete export unexpectedly mounted');
          JustMockAIResultShare.mount(host,{...test,completed:true});
        }""")
        verify_result_share(page,"Score: 0 / 160","Flexible practice",native=False)
        page.evaluate("""()=>{const host=document.getElementById('result-share-synthetic');host.replaceChildren();JustMockAIResultShare.mount(host,{completed:true,title:'SSC MTS practice mock',mode:'strict',score:-1,maximum:150,expectedQuestions:90,correct:0,wrong:1,unanswered:89,scoreLabel:'Session II merit practice score'})}""")
        verify_result_share(page,"Session II merit practice score: -1 / 150","Strict simulation",native=True)

def expected_ssc_mock_title(mock):
    special_titles={"cgl-2026-tier1-mock-14":"SSC CGL Tier I", "chsl-2026-tier1-mock-08":"SSC CHSL Tier I", "mts-2025-cbe-new-year-2027":"SSC MTS CBE", "cpo-2026-paper1-new-year-2027":"SSC CPO Paper I"}
    if mock["id"] in special_titles:
        return special_titles[mock["id"]]+" · New Year 2027 Special Mock"
    profile, family, year, stage, num = re.fullmatch(r"((cgl|chsl|mts|cpo)-(\d{4})-(tier1|cbe|paper1))-mock-(\d{2,3})", mock["id"]).groups()
    assert profile == mock["profileId"]
    label = {"tier1":"Tier I","cbe":"CBE","paper1":"Paper I"}[stage]
    return f"SSC {family.upper()} · 2027 {label} Mock {int(num):02d}"


def verify_compact_mock_series(browser):
    from datetime import datetime, timezone
    import os
    screenshot_dir=os.environ.get('MOCK_SERIES_SCREENSHOTS')
    if screenshot_dir: Path(screenshot_dir).mkdir(parents=True,exist_ok=True)
    for width,height in ((320,740),(390,844),(430,932),(1440,900)):
        with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce",service_workers="block") as context:
            page=context.new_page()
            page.clock.set_fixed_time(datetime(2026,12,31,5,30,tzinfo=timezone.utc))
            for path,selector,live_selector,calendar_url in (
                ("norcet/mock-tests/","#catalog",".weekly-card-grid [data-paper]","https://www.aiimsexams.ac.in/landingpage/key-dates"),
                ("ssc/mock-tests/cgl-2026-tier1/",".ssc-mock-series","[data-schedule-section=live] [data-ssc-mock]","https://ssc.gov.in/for-candidates/examination-calendar"),
            ):
                import time
                started=time.monotonic()
                page.goto(base+path,wait_until="domcontentloaded")
                root=page.locator(selector)
                live=root.locator(live_selector)
                expect(live).to_have_count(1,timeout=30000)
                expect(live).to_be_visible()
                page.wait_for_function("!document.documentElement.dataset.workspaceBoot")
                print(f'PREMIUM_MOCK_RENDER {path} width={width} elapsed_ms={round((time.monotonic()-started)*1000)}',flush=True)
                if screenshot_dir: page.screenshot(path=str(Path(screenshot_dir)/f"{'norcet' if path.startswith('norcet') else 'ssc'}-{width}.png"),animations="disabled")
                expect(root.locator(".series-calendar-link")).to_have_attribute("href",calendar_url)
                expect(root.locator(".series-calendar-link")).to_have_attribute("target","_blank")
                expect(root.locator(".exam-rank-label")).to_have_text("All India Rank · Coming soon")
                dock=root.locator(".series-study-tools")
                expect(dock).to_have_count(1)
                expect(dock.locator(".series-tools-heading h3")).to_have_text("Study tools")
                rules=dock.locator(".series-tools-rules")
                expect(rules).not_to_have_attribute("open","")
                chapter=dock.locator(".master-chapter-action")
                expect(chapter).to_have_count(2)
                assert abs(chapter.nth(0).bounding_box()["height"]-chapter.nth(1).bounding_box()["height"])<=2
                assert root.locator(".series-calendar-link").bounding_box()["height"]>=44
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
                nav=root.locator(".series-jump-nav")
                expect(nav).to_have_count(1)
                expect(nav.locator("[data-phase=live] .series-jump-count")).to_have_text("1")
                assert nav.locator("button:visible").evaluate_all("els=>els.every(e=>e.getBoundingClientRect().height>=44)")
                action=live.get_by_text("Open Mock Test",exact=True)
                box=action.bounding_box()
                visible_bottom=page.evaluate("""()=>{const nav=document.querySelector('.studio-nav');const r=nav?.getBoundingClientRect(),style=nav&&getComputedStyle(nav);return r&&style&&(style.position==='fixed'||style.position==='sticky')&&r.top>innerHeight/2?Math.min(innerHeight,r.top):innerHeight}""")
                # Bottom navigation can be fixed even when the target itself is technically visible.
                # Primary action and hit testing are required at every viewport, including 320px.
                assert box and box["y"]>=0 and box["y"]+box["height"]<=visible_bottom+1, f"Live action obscured: {path}, width={width}, box={box}, bottom={visible_bottom}"
                assert action.evaluate("""e=>{const r=e.getBoundingClientRect(),top=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return Boolean(top&&(top===e||e.contains(top)))}"""),f"Live action hit blocked: {path}, width={width}"
                assert live.evaluate("""e=>Boolean(e.compareDocumentPosition(document.querySelector('nav.master-chapter-actions'))&Node.DOCUMENT_POSITION_FOLLOWING)"""),"Live card must precede secondary chapter actions"
                expect(live.locator(".exam-series-card-title")).to_contain_text("2027")
                before=page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")
                nav.get_by_role("button",name="Past",exact=False).press("Enter")
                expect(root.locator("[data-schedule-section=past] > .practice-section-heading h2")).to_be_focused()
                nav.get_by_role("button",name="Live",exact=False).press("Enter")
                expect(root.locator("[data-schedule-section=live] > .practice-section-heading h2")).to_be_focused()
                rules.locator(":scope > summary").press("Enter")
                expect(rules).to_have_attribute("open","")
                rules.locator(":scope > summary").press("Enter")
                expect(rules).not_to_have_attribute("open","")
                assert page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")==before


    # Every available SSC family uses the same discovery surface; navigate the
    # actual published directory links instead of manufacturing future routes.
    with browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,reduced_motion="reduce",service_workers="block") as context:
        page=context.new_page()
        page.clock.set_fixed_time(datetime(2026,12,31,5,30,tzinfo=timezone.utc))
        page.goto(base+"ssc/mock-tests/",wait_until="domcontentloaded")
        directory=page.locator(".ts-catalog")
        expect(directory).to_be_visible(timeout=30000)
        page.wait_for_function("!document.documentElement.dataset.workspaceBoot")
        series_links=directory.locator('.ts-card[data-status=available] a.ts-open').evaluate_all("els=>els.map(a=>a.href)")
        assert series_links,"Expected currently published SSC series"
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
        if screenshot_dir:page.screenshot(path=str(Path(screenshot_dir)/"ssc-directory-390.png"),animations="disabled")
        for url in series_links:
            page.goto(url,wait_until="domcontentloaded")
            series=page.locator(".ssc-mock-series.mock-series-premium")
            expect(series).to_be_visible(timeout=30000)
            page.wait_for_function("!document.documentElement.dataset.workspaceBoot")
            expect(series.locator(".series-study-tools")).to_have_count(1)
            expect(series.locator(".series-jump-nav")).to_have_count(1)
            assert series.locator("[data-ssc-mock]").count()>0
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
            for locked in series.locator('[data-schedule-section=upcoming] [data-ssc-mock]').all():
                expect(locked.get_by_text("Open Mock Test",exact=True)).to_have_count(0)
            if screenshot_dir:
                phase=series.get_attribute("data-ssc-series")
                page.screenshot(path=str(Path(screenshot_dir)/f"ssc-{phase}-390.png"),animations="disabled")


def verify_master_series(page, inventory):
    masters=inventory.get("masterSeries", {})
    records=[r for r in masters.get("records", []) if r["profile"]=="norcet-mains-practice" and r.get("paperId")!="norcet-mains-new-year-2027-special"]
    if not records:
        return
    rec=records[0]
    profile=masters["profiles"][rec["profile"]]
    assert profile["questions"]==160 and profile["minutes"]==180 and profile["sections"]==4
    assert profile["sectionQuestions"]==40 and profile["sectionMinutes"]==45 and abs(profile["penalty"]-1/3)<1e-9
    ctx=page.context.browser.new_context(viewport=page.viewport_size, is_mobile=page.viewport_size["width"]<600, has_touch=page.viewport_size["width"]<600)
    held_calendar,count=re.subn(r"(?m)^\s*const SPECIAL_RELEASE=(?:null|\{[^\n]*\});\s*$"," const SPECIAL_RELEASE=null;\n",(site/"practice-schedule.js").read_text())
    assert count==1
    ctx.route(re.compile(r".*/practice-schedule\.js(?:\?.*)?$"),lambda route:route.fulfill(content_type="application/javascript",body=held_calendar))
    try:
        if all(any(r['number']==n for r in records) for n in range(5,14)):
            from datetime import datetime, timezone

            week_ctx=page.context.browser.new_context(viewport=page.viewport_size)
            week_page=week_ctx.new_page()
            try:
                held_calendar,count=re.subn(r"(?m)^\s*const SPECIAL_RELEASE=(?:null|\{[^\n]*\});\s*$"," const SPECIAL_RELEASE=null;\n",(site/"practice-schedule.js").read_text())
                assert count==1
                week_ctx.route(re.compile(r".*/practice-schedule\.js(?:\?.*)?$"),lambda route:route.fulfill(content_type="application/javascript",body=held_calendar))
                expected={r['number']:r['path'] for r in records}
                week_page.clock.set_fixed_time(datetime(2026,12,31,5,30,tzinfo=timezone.utc))
                week_page.goto(base+"norcet/mock-tests/")
                live=week_page.locator(".weekly-card-grid [data-paper]")
                upcoming=week_page.locator("[data-scheduled-upcoming] [data-paper]")
                expect(live).to_have_attribute("data-paper",expected[5])
                expect(upcoming).to_have_count(8)
                assert upcoming.evaluate_all("els=>els.map(e=>e.dataset.paper)")==[expected[n] for n in (6,7,8,9,10,11,12,13)]
                retained=week_page.locator('#catalog [data-schedule-section=past] .cards [data-paper]:not([data-archived])')
                expect(retained).to_have_count(4)
                assert set(retained.evaluate_all('els=>els.map(e=>e.dataset.paper)'))=={expected[n] for n in (1,2,3,4)}
                assert set(week_page.locator('#catalog [data-paper]:not([data-archived])').evaluate_all('els=>els.map(e=>e.dataset.paper)'))==set(expected.values())
                for queued in upcoming.all():
                    expect(queued.get_by_role('button',name='Open Mock Test')).to_have_count(0)
                    expect(queued.get_by_role('button',name='Start Strict Simulation')).to_have_count(0)
                expect(live.locator(".practice-window-status")).to_have_text("LIVE")
                expect(live.locator("[data-practice-countdown]")).to_have_text("Ends in 2d 00h 00m 00s")
                expect(upcoming.first.locator(".practice-window-status")).to_have_text("Locked")
                expect(upcoming.first.locator(".practice-lock-icon")).to_be_visible()
                expect(upcoming.first.locator(".practice-lock-icon")).to_have_attribute("aria-hidden","true")
                expect(upcoming.first.locator("[data-practice-countdown]")).to_have_text("Starts in 2d 00h 00m 00s")
                expect(upcoming.first.locator("[data-practice-countdown]")).to_have_attribute("aria-hidden","true")
                expect(upcoming.first.locator("time")).to_have_attribute("datetime","2027-01-02T05:30:00.000Z")
                expect(upcoming.first.locator(".practice-window-date")).to_contain_text("IST")
                expect(upcoming.first.locator(".practice-window-lock")).to_have_count(0)
                expect(week_page.locator(".weekly-heading .practice-section-count")).to_have_text("1")
                expect(week_page.locator("[data-scheduled-upcoming] .practice-section-count")).to_have_text("8")
                # Tick updates only the clock text; the catalog/lock/status nodes stay mounted.
                week_page.evaluate("()=>{window.__clockCard=document.querySelector('.weekly-card-grid [data-paper]');window.__clockStatus=window.__clockCard.querySelector('.practice-window-status')}")
                difficulty=week_page.get_by_label("Mock difficulty",exact=True)
                assert week_page.locator("#catalog .series-filter-toolbar>.mock-difficulty-controls").evaluate("e=>{const c=e.querySelector('.mock-difficulty-count').getBoundingClientRect(),s=e.querySelector('select').getBoundingClientRect();return c.right<=s.left+1&&s.width<e.clientWidth&&s.height>=44}")
                difficulty.focus()
                week_page.clock.set_fixed_time(datetime(2026,12,31,5,30,1,tzinfo=timezone.utc))
                expect(live.locator("[data-practice-countdown]")).to_have_text("Ends in 1d 23h 59m 59s",timeout=5000)
                expect(upcoming.first.locator("[data-practice-countdown]")).to_have_text("Starts in 1d 23h 59m 59s")
                expect(difficulty).to_be_focused()
                assert week_page.evaluate("()=>window.__clockCard===document.querySelector('.weekly-card-grid [data-paper]')&&window.__clockStatus===window.__clockCard.querySelector('.practice-window-status')")
                assert week_page.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
                theme_trigger=week_page.locator("#theme-slot .theme-preset-trigger")
                theme_menu=week_page.locator("#theme-slot .theme-preset-menu")
                theme_trigger.click()
                theme_menu.locator('[data-theme-option="midnight"]').click()
                expect(week_page.locator("html")).to_have_attribute("data-theme","dark")
                expect(upcoming.first.locator(".practice-lock-icon")).to_be_visible()
                assert week_page.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
                theme_trigger.click()
                theme_menu.locator('[data-theme-option="sky"]').click()
                expect(week_page.locator("html")).to_have_attribute("data-theme","light")
                expect(upcoming.first.get_by_role("button",name="Open Mock Test")).to_have_count(0)
                expect(upcoming.first.get_by_role("button",name="Start Strict Simulation")).to_have_count(0)
                before=week_page.evaluate("()=>Object.entries(localStorage).filter(([k])=>k.startsWith('nursing-master-series-v1:'))")
                week_page.goto(base+"norcet/mock-tests/mock-006/")
                locked=week_page.locator("[data-scheduled-upcoming] [data-paper]").first
                expect(locked).to_have_attribute("data-paper",expected[6])
                expect(locked.get_by_role("button",name="Open Mock Test")).to_have_count(0)
                week_page.goto(base+"master-series.html?paper="+quote(expected[6],safe=""))
                expect(week_page.locator("[data-scheduled-upcoming] [data-paper]").first).to_have_attribute("data-paper",expected[6])
                assert week_page.evaluate("()=>Object.entries(localStorage).filter(([k])=>k.startsWith('nursing-master-series-v1:'))")==before
                # Same mounted catalogue updates at the exact 48-hour boundary.
                week_page.clock.set_fixed_time(datetime(2027,1,2,5,30,tzinfo=timezone.utc))
                expect(live).to_have_attribute("data-paper",expected[6],timeout=10000)
                expect(live.get_by_role("button",name="Open Mock Test")).to_be_visible()
                expect(upcoming).to_have_count(7)
                expect(retained).to_have_count(5)
                assert week_page.locator("#catalog [data-paper]").evaluate_all("els=>new Set(els.map(e=>e.dataset.paper)).size===els.length")
                assert week_page.evaluate("()=>Object.entries(localStorage).filter(([k])=>k.startsWith('nursing-master-series-v1:'))")==before
                live.get_by_role("button",name="Start Strict Simulation").click()
                acknowledge_exam_instructions(week_page,expected_mode="Strict exam simulation")
                expect(week_page.locator("#exam")).to_be_visible(timeout=30000)
                active_key="nursing-master-series-v1:active:"+expected[6]
                history_key="nursing-master-series-v1:history:"+expected[6]
                saved=week_page.evaluate("k=>JSON.parse(localStorage.getItem(k))",active_key)
                week_page.clock.set_fixed_time(datetime(2026,12,31,5,30,tzinfo=timezone.utc))
                week_page.goto(base+"norcet/mock-tests/mock-006/")
                locked=week_page.locator("[data-scheduled-upcoming] [data-paper]").first
                expect(locked.get_by_role("button",name="Open Mock Test")).to_have_count(0)
                locked.get_by_role("button",name="Resume timed attempt").click()
                expect(week_page.locator("#exam")).to_be_visible(timeout=30000)
                assert week_page.evaluate("k=>JSON.parse(localStorage.getItem(k)).id",active_key)==saved['id']
                submit_full_mock(week_page,cancel_first=True)
                expect(week_page.locator("#results")).to_be_visible(timeout=30000)
                finished=week_page.evaluate("k=>localStorage.getItem(k)",history_key)
                assert json.loads(finished)[0]['id']==saved['id']
                week_page.clock.set_fixed_time(datetime(2027,1,4,5,30,tzinfo=timezone.utc))
                week_page.goto(base+"norcet/mock-tests/mock-006/")
                past=week_page.locator(f'#catalog [data-paper="{expected[6]}"]')
                expect(past.locator(".exam-series-card-title")).to_have_text("NORCET 12 · 2027 Mains Full Mock 06")
                expect(past.locator(".practice-window")).to_have_attribute("data-practice-phase","past")
                past.get_by_role("button",name="Start Strict Simulation").click()
                acknowledge_exam_instructions(week_page,expected_mode="Strict exam simulation")
                expect(week_page.locator("#exam")).to_be_visible(timeout=30000)
                assert week_page.evaluate("k=>JSON.parse(localStorage.getItem(k)).id",active_key)!=saved['id']
                assert week_page.evaluate("k=>localStorage.getItem(k)",history_key)==finished
                # A previously displayed live paper retains real local history/resume even while new starts are locked.
                week_page.clock.set_fixed_time(datetime(2027,1,10,5,30,tzinfo=timezone.utc))
                week_page.goto(base+"norcet/mock-tests/mock-010/")
                requeued=week_page.locator(f'[data-paper="{expected[10]}"]')
                expect(requeued.locator(".exam-series-card-title")).to_have_text("NORCET 12 · 2027 Mains Full Mock 10")
                expect(requeued.locator(".practice-window")).to_have_attribute("data-practice-phase","live")
                requeued.get_by_role("button",name="Start Strict Simulation").click()
                acknowledge_exam_instructions(week_page,expected_mode="Strict exam simulation")
                expect(week_page.locator("#exam")).to_be_visible(timeout=30000)
                requeued_active="nursing-master-series-v1:active:"+expected[10]
                requeued_history="nursing-master-series-v1:history:"+expected[10]
                old_id=week_page.evaluate("k=>JSON.parse(localStorage.getItem(k)).id",requeued_active)
                week_page.clock.set_fixed_time(datetime(2026,12,31,5,30,tzinfo=timezone.utc))
                week_page.goto(base+"norcet/mock-tests/mock-010/")
                expect(requeued.locator(".practice-window-status")).to_have_text("Locked")
                expect(requeued.get_by_role("button",name="Open Mock Test")).to_have_count(0)
                requeued.get_by_role("button",name="Resume timed attempt").click()
                expect(week_page.locator("#exam")).to_be_visible(timeout=30000)
                assert week_page.evaluate("k=>JSON.parse(localStorage.getItem(k)).id",requeued_active)==old_id
                submit_full_mock(week_page,cancel_first=True)
                expect(week_page.locator("#results")).to_be_visible(timeout=30000)
                stored=week_page.evaluate("k=>localStorage.getItem(k)",requeued_history)
                assert json.loads(stored)[0]['id']==old_id
                week_page.goto(base+"norcet/mock-tests/mock-010/")
                expect(requeued.locator(".practice-window-status")).to_have_text("Locked")
                expect(requeued.get_by_role("button",name="Open Mock Test")).to_have_count(0)
                requeued.locator("details.history summary").first.click()
                requeued.locator("details.history button").first.click()
                expect(week_page.locator("#results")).to_be_visible(timeout=30000)
                assert week_page.evaluate("k=>localStorage.getItem(k)",requeued_history)==stored
                week_page.clock.set_fixed_time(datetime(2027,1,18,5,30,tzinfo=timezone.utc))
                week_page.goto(base+"norcet/mock-tests/")
                expect(retained).to_have_count(13)
                expect(upcoming).to_have_count(0)
                assert set(retained.evaluate_all('els=>els.map(e=>e.dataset.paper)'))==set(expected.values())
                expect(requeued.get_by_role("button",name="Open Mock Test")).to_be_visible()
                assert week_page.evaluate("k=>localStorage.getItem(k)",requeued_history)==stored
            finally:
                week_ctx.close()
        exam=ctx.new_page()
        exam.goto(base+"?library=1", wait_until="domcontentloaded")
        entry=exam.locator("#master-series-entry")
        expect(entry).to_be_visible(timeout=30000)
        entry.click()
        card=exam.locator(f'[data-paper="{rec["path"]}"]')
        expect(card.locator(".exam-series-card-title")).to_have_text(f"NORCET 12 · 2027 Mains Full Mock {rec['number']:02d}")
        expect(card).to_be_visible(timeout=30000)
        expect(exam.locator(".master-topbar .brand img")).to_be_visible()
        expect(exam.locator(".master-topbar .brand img")).to_have_attribute("src","./favicon.svg?v=3-justmockai")
        nav=exam.locator(".master-topbar .studio-nav")
        expect(nav).to_be_visible()
        if exam.viewport_size["width"]>=701:
            active=nav.locator(":scope > a[aria-current=page]")
            expect(active).to_be_visible()
            expect(active).to_have_text("Mock series")
            assert active.locator("svg").inner_html()!=nav.get_by_role("link",name="My Progress").locator("svg").inner_html()
            expect(nav.get_by_role("link",name="Home")).to_have_attribute("href","./?exam=nursing")
            toggle=exam.locator("#master-rail-toggle")
            if toggle.is_visible():
                initial=toggle.get_attribute("aria-pressed")
                toggle.click()
                expect(toggle).to_have_attribute("aria-pressed","false" if initial=="true" else "true")
                exam.reload(wait_until="domcontentloaded")
                expect(card).to_be_visible(timeout=30000)
                expect(toggle).to_have_attribute("aria-pressed","false" if initial=="true" else "true")
                toggle.click()
                expect(toggle).to_have_attribute("aria-pressed",initial)
        else:
            active=nav.locator(":scope > #master-series-nav")
            expect(active).to_be_visible()
            expect(active).to_have_attribute("aria-current","page")
            expect(active).to_have_text("Mock series")
            assert active.locator("svg").inner_html()!=nav.get_by_role("link",name="My Progress").locator("svg").inner_html()
            more=nav.locator(".master-mobile-nav")
            expect(more.locator("summary")).to_be_visible()
            links=nav.locator(":scope > a:visible, :scope > details > summary:visible")
            expect(links).to_have_count(6)
            assert links.all_text_contents()==["Home","Library","Mock series","My Progress","Metrics","More"]
            for link in links.all():
                box=link.bounding_box()
                assert box and box["width"]>=44 and box["height"]>=44 and box["x"]>=0 and box["x"]+box["width"]<=exam.viewport_size["width"]+2
            more.locator("summary").click()
            expect(more.locator(".nav-more-links")).to_be_visible()
            expect(more.get_by_role("link",name="Saved")).to_be_visible()
            expect(more.get_by_role("link",name="Resume")).to_be_visible()
            expect(more.get_by_role("link",name="Mock series")).to_have_count(0)
            more.get_by_role("link",name="Saved").press("Escape")
            expect(more.locator(".nav-more-links")).to_be_hidden()
        weekly=exam.locator(".weekly-feature")
        expect(weekly.get_by_role("heading",name="Live mock tests")).to_be_visible()
        assert weekly.locator(".practice-window[data-practice-phase=live]").count() <= 1
        expect(exam.get_by_role("heading",name="Past mocks")).to_be_visible()
        assert exam.locator("#catalog .card[data-paper]").evaluate_all("els=>new Set(els.map(e=>e.dataset.paper)).size===els.length")
        start=card.get_by_role("button",name="Open Mock Test")
        assert start.bounding_box()["height"]>=44 and start.bounding_box()["width"]<180
        assert start.evaluate("e=>{const s=getComputedStyle(e,'::before');return [s.top,s.bottom]}")==["6px","6px"]
        assert start.evaluate("e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'"), "Full hit area must stay transparent"
        assert exam.locator(".series-overview").evaluate("e=>getComputedStyle(e).backgroundColor")==card.evaluate("e=>getComputedStyle(e).backgroundColor")
        theme_picker=exam.locator("#theme-slot .theme-preset-trigger")
        theme_menu=exam.locator("#theme-slot .theme-preset-menu")
        expect(theme_picker).to_be_visible()
        expect(theme_picker).to_have_text("◐")
        expect(theme_picker).to_have_attribute("aria-label","Theme")
        expect(theme_picker).to_have_attribute("aria-haspopup","menu")
        expect(theme_picker).to_have_attribute("aria-expanded","false")
        expect(theme_menu).to_be_hidden()
        assert theme_picker.bounding_box()["height"]>=44 and theme_picker.bounding_box()["width"]>=44
        expect(exam.locator("#theme")).to_have_count(0)
        theme_picker.click()
        expect(theme_picker).to_have_attribute("aria-expanded","true")
        expect(theme_menu).to_be_visible()
        expect(theme_menu.locator('[role="menuitemradio"]')).to_have_count(7)
        expect(theme_menu.locator('[role="menuitemradio"][aria-checked="true"]')).to_have_count(1)
        box=theme_menu.bounding_box()
        assert box["x"]>=0 and box["x"]+box["width"]<=exam.viewport_size["width"]+2
        theme_menu.locator('[data-theme-option="sky"]').click()
        expect(theme_menu).to_be_hidden()
        expect(theme_picker).to_have_attribute("aria-expanded","false")
        expect(exam.locator("html")).to_have_attribute("data-theme-preset","sky")
        expect(exam.locator("html")).to_have_attribute("data-theme","light")
        assert card.get_by_role("button",name="Open Mock Test").evaluate("e=>getComputedStyle(e,\'::before\').backgroundColor")== "rgb(23, 102, 176)"
        theme_picker.click()
        expect(theme_menu.locator('[data-theme-option="sky"]')).to_have_attribute("aria-checked","true")
        theme_menu.locator('[data-theme-option="midnight"]').click()
        expect(exam.locator("html")).to_have_attribute("data-theme-preset","midnight")
        expect(exam.locator("html")).to_have_attribute("data-theme","dark")
        assert card.get_by_role("button",name="Open Mock Test").evaluate("e=>getComputedStyle(e,\'::before\').backgroundColor")== "rgb(167, 206, 255)"
        theme_picker.click()
        theme_menu.locator('[data-theme-option="sky"]').click()
        if len(records)<100:
            expect(exam.locator(".series-upcoming")).to_contain_text("More NORCET Mains mock tests in preparation")
            expect(exam.locator(".series-upcoming a,.series-upcoming button")).to_have_count(0)
        assert exam.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
        expect(card).to_have_class(re.compile("exam-series-card"))
        expect(card.locator(".exam-series-card-title")).to_be_visible()
        expect(card.locator(".exam-series-card-actions")).to_be_visible()
        expect(exam.locator(".weekly-card-grid")).to_have_class(re.compile("exam-series-grid"))
        original_attempt=exam.evaluate("p=>localStorage.getItem('nursing-master-series-v1:active:'+p)",rec["path"])
        expect(card).to_have_class(re.compile("exam-clickable-card"))
        expect(card.get_by_role("button",name="Open Mock Test")).to_have_class(re.compile("exam-card-primary-link"))
        # Programmatic focus of an article/containing workspace must not swallow the card action.
        card.evaluate("el=>{el.tabIndex=-1}")
        if exam.viewport_size["width"]<600: card.locator(".exam-series-card-title").tap()
        else: card.locator(".exam-series-card-title").click()
        expect(exam.locator("dialog.exam-instructions[open]")).to_be_visible()
        exam.locator("dialog.exam-instructions[open]").get_by_role("button",name="Cancel",exact=True).click()
        expect(exam.locator("dialog.exam-instructions[open]")).to_have_count(0)
        assert exam.evaluate("p=>localStorage.getItem('nursing-master-series-v1:active:'+p)",rec["path"])==original_attempt
        card.get_by_role("button",name="Start Strict Simulation").click()
        expect(exam.locator("dialog.exam-instructions")).to_be_visible()
        exam.locator("dialog.exam-instructions").get_by_role("button",name="Cancel",exact=True).click()
        expect(exam.locator("dialog.exam-instructions")).to_have_count(0)
        assert exam.evaluate("p=>localStorage.getItem('nursing-master-series-v1:active:'+p)",rec["path"])==original_attempt
        expect(exam.locator("#exam")).to_be_hidden()
        # A failed source response restores the actual catalog and leaves saved
        # attempts untouched. A later genuine attempt can retry normally.
        exam.evaluate("""p=>{const original=fetch.bind(window);let failed=false;
          window.fetch=(input,init)=>{const path=decodeURIComponent(new URL(typeof input==='string'?input:input.url||String(input),document.baseURI).pathname);
            if(!failed&&path.endsWith('/source-cache/'+p)){failed=true;return Promise.resolve(new Response('',{status:503}))}
            return original(input,init)};
        }""",rec["path"])
        card.get_by_role("button",name="Start Strict Simulation").click()
        acknowledge_exam_instructions(exam,expected_mode="Strict exam simulation")
        expect(exam.locator("#status")).to_have_text("The approved paper could not be loaded.")
        expect(exam.locator("#workspace-startup")).to_have_count(0)
        expect(card).to_be_visible()
        expect(exam.locator("#exam")).to_be_hidden()
        assert exam.evaluate("p=>localStorage.getItem('nursing-master-series-v1:active:'+p)",rec["path"])==original_attempt
        # Hold the real approved paper after accepting instructions. The catalog
        # must remain under the existing centered cover, and no timed attempt
        # may exist before the source is verified. Run in both test viewports.
        exam.evaluate("""p=>{let release;const gate=new Promise(r=>release=r),original=fetch.bind(window);
          window.__releaseMasterPaper=()=>{window.__masterReleasedAt=Date.now();release()};window.__masterPaperRequests=0;
          window.fetch=(input,init)=>{const path=decodeURIComponent(new URL(typeof input==='string'?input:input.url||String(input),document.baseURI).pathname);
            if(!path.endsWith('/source-cache/'+p))return original(input,init);
            window.__masterPaperRequests++;return gate.then(()=>original(input,init))};
        }""",rec["path"])
        card.get_by_role("button",name="Start Strict Simulation").click()
        acknowledge_exam_instructions(exam,expected_mode="Strict exam simulation",exercise_back=True)
        exam.wait_for_function("window.__masterPaperRequests===1",timeout=10000)
        expect(exam.locator("#workspace-startup .workspace-startup-indicator")).to_be_visible()
        expect(exam.locator("body > main")).to_be_hidden()
        expect(exam.locator("#catalog")).to_be_hidden()
        expect(exam.locator("#exam")).to_be_hidden()
        assert exam.evaluate("p=>localStorage.getItem('nursing-master-series-v1:active:'+p)",rec["path"])==original_attempt
        exam.evaluate("window.__releaseMasterPaper()")
        expect(exam.locator("#workspace-startup")).to_have_count(0,timeout=30000)
        expect(exam.locator("#exam")).to_be_visible(timeout=30000)
        assert exam.evaluate("p=>JSON.parse(localStorage.getItem('nursing-master-series-v1:active:'+p)).start>=window.__masterReleasedAt",rec["path"])
        expect(nav).to_be_hidden()
        expect(exam.locator("#exam .exam-header strong")).to_have_text("Section 1 of 4")
        expect(exam.locator("#section-ring")).to_be_visible()
        expect(exam.locator("#leave-note")).to_have_text("Timer keeps running. Sections still lock.")
        expect(exam.get_by_role("button",name="Save and Leave")).to_have_attribute("aria-describedby","leave-note")
        assert exam.locator("#exam .palette button").first.bounding_box()["height"]>=44
        assert exam.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
        expect(exam.locator("#exam .palette button")).to_have_count(40)
        expect(exam.locator("#exam .exam-guest")).to_contain_text("Guest")
        expect(exam.locator("#exam .exam-guest-avatar svg")).to_be_visible()
        expect(exam.locator("#exam.exam-simulator-shell .exam-simulator-question")).to_be_visible()
        expect(exam.locator("#exam .exam-simulator-palette")).to_be_visible()
        expect(exam.locator("#exam .exam-camera-note")).to_contain_text("Practice only")
        focus_action=exam.locator("#exam .exam-focus-toggle")
        assert focus_action.evaluate("e=>getComputedStyle(e).backgroundColor")=="rgb(109, 40, 217)"
        camera=exam.locator("#exam .exam-camera-toggle")
        if camera.count():
            expect(camera).to_have_text("Enable Camera Preview")
            assert camera.evaluate("e=>getComputedStyle(e).backgroundColor")=="rgb(109, 40, 217)"
            exam.evaluate("""()=>Object.defineProperty(navigator.mediaDevices,'getUserMedia',{configurable:true,value:()=>Promise.reject(new DOMException('denied','NotAllowedError'))})""")
            camera.click()
            expect(exam.locator("#exam .exam-camera-status")).to_contain_text("permission denied")
            expect(exam.locator("#exam .exam-guest-avatar svg")).to_be_visible()
        if exam.viewport_size["width"]<=600:
            palette_toggle=exam.locator("#exam .exam-simulator-palette-disclosure > summary")
            palette_toggle.click()
            expect(exam.locator("#exam .palette")).to_be_hidden()
            palette_toggle.click()
            expect(exam.locator("#exam .palette")).to_be_visible()
        expect(exam.locator("body")).to_have_attribute("data-mock-focus","true")
        expect(exam.locator("body > .topbar")).to_be_hidden()
        expect(exam.locator("body > footer")).to_be_hidden()
        exam.get_by_role("button",name="Exit Focus",exact=True).click()
        expect(exam.locator("body")).to_have_attribute("data-mock-focus","false")
        expect(exam.locator("body > .topbar")).to_be_visible()
        exam.get_by_role("button",name="Enter Focus",exact=True).click()
        expect(exam.locator("body > .topbar")).to_be_hidden()
        exam.keyboard.press("Escape")
        expect(exam.locator("body > .topbar")).to_be_visible()
        expect(exam.locator("#exam .question")).to_be_visible()
        expect(exam.locator("#exam .exam-rank-notice")).to_have_count(0)
        expect(exam.locator(".exam-rank-notice:visible")).to_have_count(0)
        exam.get_by_role("button",name="Enter Focus",exact=True).click()
        expect(exam.locator("body > .topbar")).to_be_hidden()
        assert exam.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
        assert exam.locator("#exam").evaluate("""e=>{const q=e.querySelector('.question').getBoundingClientRect(),p=e.querySelector('.exam-palette-sidebar').getBoundingClientRect();return innerWidth>=850?q.right<=p.left+2:p.top>=q.bottom-2}"""), "Question and palette must use the appropriate responsive layout"
        expect(exam.locator("#exam .result-card")).to_have_count(0)
        keys=exam.evaluate("""async p=>parseBank(await (await fetch('./source-cache/'+p)).text()).items.slice(0,2).map(q=>q.key)""",rec["path"])
        # Isolated local streak: merely starting, navigating, reviewing or failing to
        # persist an answer must not count a day. Count only an actual saved selection.
        day_key=exam.evaluate("()=>NursingStreak.DAY_PREFIX+NursingStreak.localStudyDay(new Date())")
        assert exam.evaluate("k=>localStorage.getItem(k)",day_key) is None
        exam.get_by_role("button",name="Mark for Review").click()
        exam.get_by_role("button",name="Remove Review Mark").click()
        exam.get_by_role("button",name="Next Question",exact=True).click()
        exam.get_by_role("button",name="Previous Question",exact=True).click()
        assert exam.evaluate("k=>localStorage.getItem(k)",day_key) is None
        first_wrong=next(k for k in "ABCD" if k!=keys[0])
        exam.evaluate("""()=>{const original=Storage.prototype.setItem;window.__testMasterSetItem=original;Storage.prototype.setItem=function(k,v){if(k.startsWith('nursing-master-series-v1:active:'))throw new Error('Simulated attempt persistence failure');return original.call(this,k,v)}}""")
        try:
            exam.locator("input[name=answer][value="+first_wrong+"]").check()
            assert exam.evaluate("k=>localStorage.getItem(k)",day_key) is None
        finally:
            exam.evaluate("""()=>{Storage.prototype.setItem=window.__testMasterSetItem;delete window.__testMasterSetItem}""")
        exam.locator("input[name=answer][value="+keys[0]+"]").check()
        assert exam.evaluate("k=>localStorage.getItem(k)",day_key)=="1"
        activity_page=None
        if exam.viewport_size["width"]==390:
            activity_page=ctx.new_page()
            activity_page.goto(base+"?exam=nursing",wait_until="domcontentloaded")
            expect(activity_page.locator(".daily-progress-label strong")).to_have_text("1 / 50 MCQs",timeout=30000)
            expect(activity_page.locator(".streak-check-in")).to_have_text("Today counted ✓")
        exam.wait_for_timeout(200)
        exam.get_by_role("button",name="Next Question",exact=True).click()
        wrong=next(k for k in "ABCD" if k!=keys[1])
        exam.locator("input[name=answer][value="+wrong+"]").check()
        exam.get_by_role("button",name="Mark for Review").click()
        assert exam.evaluate("()=>NursingStreak.readRecordedDays().length")==1
        assert exam.evaluate("()=>{const rows=NursingStreak.readRecordedAnswers();return rows.length===2&&rows.every(r=>!r.outcome)}")
        # The real Home/Metrics entry reads saved selections before an exam ends.
        if activity_page is not None:
            try:
                expect(activity_page.locator(".daily-progress-label strong")).to_have_text("2 / 50 MCQs",timeout=30000)
                expect(activity_page.locator(".streak-check-in")).to_have_text("Today counted ✓")
                assert activity_page.evaluate("()=>{const d=performanceStudyStats(loadRoutine()).daily;return d.solved===2&&d.unknown===2&&d.graded===0}")
                activity_page.goto(base+"?metrics=1&exam=nursing",wait_until="domcontentloaded")
                expect(activity_page.locator("#metrics .metrics-streak .streak-detail")).to_have_text("2 answers recorded today.",timeout=30000)
            finally:
                activity_page.close()
        key="nursing-master-series-v1:active:"+rec["path"]
        # At the final item, the real NORCET section remains open for its entire
        # allotted window; a clear live countdown and review action replace a dead Next.
        exam.locator("#exam .palette button").last.click()
        expect(exam.locator("#exam .question>p").first).to_have_text("Question 40 of 160")
        expect(exam.locator("#section-end-note")).to_contain_text("Section 2 opens automatically in")
        expect(exam.locator("#section-end-count")).to_have_text("2 / 40 answered · 1 marked for review")
        expect(exam.locator("#section-end-clock")).to_be_visible()
        expect(exam.get_by_role("button",name="Review Section")).to_be_enabled()
        expect(exam.get_by_role("button",name="Next Question",exact=True)).to_have_count(0)
        assert exam.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
        exam.get_by_role("button",name="Review Section").click()
        expect(exam.locator("#exam .question>p").first).to_have_text("Question 2 of 160")
        expect(exam.locator("#exam .exam-header strong")).to_have_text("Section 1 of 4")
        exam.locator("#exam .palette button").last.click()
        expect(exam.locator("#section-end-note")).to_contain_text("Section 2 opens automatically in")
        if exam.viewport_size["width"]==390:
            # Isolated synthetic storage only: all 40 answered still cannot
            # advance early, and restoring original selections keeps score proof.
            exam.evaluate("""async ([k,path])=>{const a=JSON.parse(localStorage.getItem(k));window.__savedBoundaryAnswers={...a.answers};const items=parseBank(await(await fetch('./source-cache/'+path)).text()).items.slice(0,40);for(const q of items)a.answers[q.id]=q.key;a.lastSeen=Math.max(a.lastSeen,Date.now())+10;localStorage.setItem(k,JSON.stringify(a))}""",[key,rec["path"]])
            expect(exam.locator("#section-end-count")).to_have_text("40 / 40 answered · 1 marked for review",timeout=10000)
            expect(exam.locator("#exam .exam-header strong")).to_have_text("Section 1 of 4")
            exam.evaluate("""k=>{const a=JSON.parse(localStorage.getItem(k));a.answers=window.__savedBoundaryAnswers;delete window.__savedBoundaryAnswers;a.lastSeen=Math.max(a.lastSeen,Date.now())+10;localStorage.setItem(k,JSON.stringify(a))}""",key)
            expect(exam.locator("#section-end-count")).to_have_text("2 / 40 answered · 1 marked for review",timeout=10000)
        exam.get_by_role("button",name="Save and Leave").click()
        expect(nav).to_be_visible()
        expect(card.get_by_role("button",name="Resume timed attempt")).to_be_visible()
        expect(exam.locator("#catalog")).to_contain_text("Saving or leaving alone does not pause the timer.")
        expect(exam.locator("#catalog")).to_contain_text("In flexible practice, Pause Timer freezes time until you resume.")
        expect(exam.locator("#catalog")).to_contain_text("Strict simulation never pauses.")
        exam.evaluate("""k=>{let a=JSON.parse(localStorage.getItem(k));a.lastSeen=a.start+45*60000+1000;localStorage.setItem(k,JSON.stringify(a))}""",key)
        exam.reload(wait_until="domcontentloaded")
        expect(card.get_by_role("button",name="Resume timed attempt")).to_be_visible(timeout=30000)
        expect(exam.locator("html")).to_have_attribute("data-theme-preset","sky")
        theme_picker.click()
        expect(theme_menu.locator('[data-theme-option="sky"]')).to_have_attribute("aria-checked","true")
        theme_menu.locator('[data-theme-option="sky"]').press("Escape")
        expect(theme_menu).to_be_hidden()
        expect(theme_picker).to_be_focused()
        card.get_by_role("button",name="Resume timed attempt").click()
        expect(exam.locator("#exam .exam-header strong")).to_have_text("Section 2 of 4",timeout=10000)
        expect(exam.locator("#exam .palette button")).to_have_count(40)
        expect(exam.locator("#exam .palette button").first).to_have_text("41")
        expect(exam.locator("#master-question-heading")).to_be_focused()
        expect(exam.locator("#exam .question>p").first).to_have_text("Question 41 of 160")
        expect(exam.locator("#status")).to_contain_text("Section 2 is open. Earlier sections are locked.")
        expect(exam.get_by_role("button",name="Previous Question",exact=True)).to_be_disabled()
        assert exam.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
        exam.locator("#exam .palette button").last.click()
        expect(exam.locator("#section-end-note")).to_contain_text("Section 3 opens automatically in")
        exam.evaluate("""()=>{window.__oldSectionReview=[...document.querySelectorAll('#exam button')].find(b=>b.textContent==='Review Section');window.__oldSectionAnswer=document.querySelector('#exam input[name=answer][value=A]')}""")
        exam.evaluate("""k=>{let a=JSON.parse(localStorage.getItem(k));a.lastSeen=a.start+90*60000;localStorage.setItem(k,JSON.stringify(a))}""",key)
        expect(exam.locator("#exam .exam-header strong")).to_have_text("Section 3 of 4",timeout=10000)
        expect(exam.locator("#exam .palette button").first).to_have_text("81")
        expect(exam.locator("#master-question-heading")).to_be_focused()
        expect(exam.locator("#exam .question>p").first).to_have_text("Question 81 of 160")
        exam.evaluate("""()=>{window.__oldSectionReview.click();window.__oldSectionAnswer.checked=true;window.__oldSectionAnswer.dispatchEvent(new Event('change'));delete window.__oldSectionReview;delete window.__oldSectionAnswer}""")
        expect(exam.locator("#exam .question>p").first).to_have_text("Question 81 of 160")
        assert exam.evaluate("k=>Object.keys(JSON.parse(localStorage.getItem(k)).answers).length",key)==2
        exam.evaluate("""k=>{let a=JSON.parse(localStorage.getItem(k));a.lastSeen=a.start+135*60000+1000;localStorage.setItem(k,JSON.stringify(a))}""",key)
        expect(exam.locator("#exam .exam-header strong")).to_have_text("Section 4 of 4",timeout=10000)
        expect(exam.locator("#exam .palette button").first).to_have_text("121")
        expect(exam.locator("#exam .palette button")).to_have_count(40)
        exam.locator("#exam .palette button").last.click()
        expect(exam.locator("#section-end-note")).to_contain_text("The exam submits automatically in")
        exam.evaluate("""k=>{let a=JSON.parse(localStorage.getItem(k));a.lastSeen=a.start+180*60000+1000;localStorage.setItem(k,JSON.stringify(a))}""",key)
        acknowledge_mock_completion(exam,"#results")
        expect(exam.locator("#results")).to_be_visible(timeout=10000)
        expect(nav).to_be_visible()
        expect(exam.locator("#results")).to_contain_text("Score: 0.67 / 160")
        expect(exam.locator("#results")).to_contain_text("Exam duration: 3h 0m 0s")
        expect(exam.locator("#results")).to_contain_text("Subject performance")
        verify_result_share(exam,"Score: 0.67 / 160","Strict simulation",native=True)
        saved=exam.evaluate("k=>JSON.parse(localStorage.getItem(k))[0]","nursing-master-series-v1:history:"+rec["path"])
        assert saved["timing"]["durationMs"]==180*60000 and len(saved["timing"]["sectionElapsedMs"])==4
        assert len(saved["subjects"])==35 and sum(saved["timing"]["questionMs"].values())>0
        assert sum(r["correct"]+r["wrong"]+r["skipped"] for r in saved["subjects"])==160
        # Regression: the real post-submit answer review must work on narrow phones.
        review=exam.locator(".answer-review")
        expect(review.locator(".answer-review-card")).to_have_count(10)
        for number,state in [(1,"correct"),(2,"incorrect"),(3,"unanswered")]:
            result=review.locator(f'.answer-review-card[data-question="{number}"]')
            expect(result).to_have_attribute("data-result",state)
            result.locator("summary").click()
            expect(result.locator(".pace-note")).to_contain_text("target")
            expect(result.locator(".rationale")).to_be_visible()
            expect(result.locator(".rationale")).not_to_contain_text("[Source](")
            expect(result.locator('.review-option[data-correct="true"]')).to_contain_text("✓ Correct")
            if state=="correct":
                expect(result.locator('.review-option[data-selected="true"][data-correct="true"]')).to_contain_text("Your answer")
            elif state=="incorrect":
                expect(result.locator('.review-option[data-selected="true"][data-correct="false"]')).to_contain_text("✕ Your answer")
            else:
                expect(result.locator('.review-option[data-selected="true"]')).to_have_count(0)
                expect(result.locator(".review-answer-note")).to_contain_text("Unanswered")
            assert exam.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
        expect(review.locator('.answer-review-card[data-question="1"] .rationale-option')).to_have_count(4)
        expect(review.locator('.answer-review-card[data-question="1"] .result-references a').first).to_have_attribute("href",__import__("re").compile(r"^https://www\.cdc\.gov/"))
        exam.locator(".subject-results summary").click()
        expect(exam.locator(".subject-list .subject-row")).to_have_count(35)
        assert exam.locator(".subject-list .subject-row").evaluate_all("els=>els.every(e=>e.scrollWidth<=e.clientWidth+2&&e.innerText.trim().length>0)")
        expect(review.locator(".review-pager [role=status]")).to_have_text("1–10 of 160")
        review.get_by_role("button",name="Next review page").click()
        expect(review.locator(".answer-review-card").first).to_have_attribute("data-question","11")
        review.get_by_role("button",name="Incorrect 1").click()
        expect(review.locator(".answer-review-card")).to_have_count(1)
        expect(review.locator(".answer-review-card").first).to_have_attribute("data-question","2")
        review.get_by_role("button",name="Unanswered 158").click()
        expect(review.locator(".answer-review-card")).to_have_count(10)
        expect(review.locator(".answer-review-card").first).to_have_attribute("data-question","3")
        assert exam.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
        exam.get_by_role("button",name="Back to Mock Series").click()
        card.locator(".history summary").click()
        card.locator(".history button").first.click()
        expect(exam.locator("#results")).to_contain_text("Score: 0.67 / 160")
        expect(exam.locator(".answer-review-card")).to_have_count(10)
        assert exam.evaluate("()=>NursingStreak.readRecordedDays().length")==1
        assert exam.evaluate("()=>{const rows=NursingStreak.readRecordedAnswers();return rows.length===2&&rows.filter(r=>r.outcome==='correct').length===1&&rows.filter(r=>r.outcome==='incorrect').length===1}")
        print("Local streak: only successfully persisted selected answers count, no duplicate across navigation/history",flush=True)
        print("Post-submit review: correct/incorrect/unanswered options, explanations, official link, subject rows, pagination and history replay fit at "+str(page.viewport_size),flush=True)
        print("Mains simulator: exact paper, negative score, section locks, timed history, subject accuracy and viewport passed",flush=True)
        if exam.viewport_size["width"]==390:
            # The published original is used as an immutable base in a dedicated,
            # synthetic catalog containing a nonpublic versioned replacement.
            # No learner storage or production source is modified.
            archived_ctx=page.context.browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,reduced_motion="reduce")
            try:
                archived_page=archived_ctx.new_page()
                fixture=exam.evaluate("""async path=>{const old=await(await fetch('./source-cache/'+path)).text();const changed=old.replace(/^#{2,6}\\s+(?:Q(?:uestion)?\\s*)?(\\d+)[.):]\\s+(.+)$/im,m=>m+' [synthetic replacement fixture]');const b=parseBank(changed),original=parseBank(old);return {source:changed,signature:bankSignature(b.items),oldSignature:bankSignature(original.items),oldStem:original.items[0].stem,firstId:original.items[0].id,firstKey:original.items[0].key}}""",rec["path"])
                assert fixture["oldSignature"]==rec["signature"] and fixture["signature"]!=rec["signature"]
                # The selected active paper may itself be a reviewed v2/v3.
                # Generate a valid unoccupied successor instead of appending "-v2"
                # to an already-versioned basename (which the real path guard rejects).
                parts=__import__("re").fullmatch(r"(Mock-Tests/NORCET-Mains-Test-Series-\d{3}-160)(?:-v([2-9]|[1-9]\d))?\.md",rec["path"])
                assert parts, "Expected a valid Mains source path for archive fixture"
                occupied={r["path"] for r in masters["records"]+masters.get("archives",[])}
                version=int(parts.group(2) or 1)+1
                successor=f"{parts.group(1)}-v{version}.md"
                while successor in occupied:
                    version+=1
                    successor=f"{parts.group(1)}-v{version}.md"
                assert successor not in occupied and successor!=rec["path"]
                v2=dict(rec,path=successor,signature=fixture["signature"])
                previous=dict(rec,archived=True,successor=v2["path"],title=rec["title"]+" (Previous version)")
                payload=dict(inventory)
                payload["masterSeries"]=dict(masters,records=[v2 if r["path"]==rec["path"] else r for r in masters["records"]],archives=[previous])
                archived_page.route("**/study-metrics.json",lambda route:route.fulfill(json=payload))
                archived_page.route("**/source-cache/"+v2["path"],lambda route:route.fulfill(content_type="text/markdown;charset=utf-8",body=fixture["source"]))
                initial_result=dict(saved,id="fixture-original-completed")
                old_key="nursing-master-series-v1:active:"+rec["path"]
                old_history="nursing-master-series-v1:history:"+rec["path"]
                new_key="nursing-master-series-v1:active:"+v2["path"]
                seed={"key":old_key,"history":old_history,"signature":rec["signature"],"result":initial_result,"firstId":fixture["firstId"],"firstKey":fixture["firstKey"]}
                archived_page.add_init_script("""(() => {const s="""+__import__("json").dumps(seed)+""";if(localStorage.getItem("master-archive-fixture"))return;localStorage.setItem("master-archive-fixture","1");const now=Date.now(),start=now-45*60000-1000;localStorage.setItem(s.key,JSON.stringify({id:'fixture-original-active',signature:s.signature,start,lastSeen:now,answers:{[s.firstId]:s.firstKey},marked:{},current:0}));localStorage.setItem(s.history,JSON.stringify([s.result]));})()""")
                archived_page.goto(base+"master-series.html",wait_until="domcontentloaded")
                original=archived_page.locator("#catalog [data-archived=true]")
                replacement=archived_page.locator(f'#catalog .card[data-paper="{v2["path"]}"]').filter(has=archived_page.get_by_role("button",name="Open Mock Test"))
                expect(original.locator(".exam-series-card-title")).to_have_text(f"NORCET 12 · 2027 Mains Full Mock {rec['number']:02d} · Earlier version")
                expect(replacement.locator(".exam-series-card-title")).to_have_text(f"NORCET 12 · 2027 Mains Full Mock {rec['number']:02d}")
                expect(original).to_have_count(1)
                expect(original).to_have_attribute("data-paper",rec["path"])
                expect(original.get_by_role("button",name="Open Mock Test")).to_have_count(0)
                expect(original.get_by_role("button",name="Flexible practice",exact=True)).to_have_count(0)
                expect(original.get_by_role("button",name="Resume timed attempt")).to_be_visible()
                expect(replacement).to_have_attribute("data-paper",v2["path"])
                expect(replacement.locator(".history")).to_have_count(0)
                initial_bytes=archived_page.evaluate("keys=>keys.map(k=>localStorage.getItem(k))",[old_key,old_history,new_key])
                original.locator(".history summary").click()
                original.locator(".master-history-body > button").first.click()
                expect(archived_page.locator("#results")).to_contain_text("Score: 0.67 / 160")
                result=archived_page.locator('.answer-review-card[data-question="1"]')
                expect(result).to_have_attribute("data-result","correct")
                expect(result).to_contain_text(fixture["oldStem"])
                assert archived_page.evaluate("keys=>keys.map(k=>localStorage.getItem(k))",[old_key,old_history,new_key])==initial_bytes
                archived_page.get_by_role("button",name="Back to Mock Series").click()
                original.get_by_role("button",name="Resume timed attempt").click()
                expect(archived_page.locator("#exam .exam-header strong")).to_have_text("Section 2 of 4")
                expect(archived_page.locator("#exam .palette button").first).to_have_text("41")
                expect(archived_page.get_by_role("button",name="Previous Question",exact=True)).to_be_disabled()
                archived_page.get_by_role("button",name="Save and Leave").click()
                resumed=archived_page.evaluate("k=>JSON.parse(localStorage.getItem(k))",old_key)
                assert resumed["start"]==__import__("json").loads(initial_bytes[0])["start"] and resumed["signature"]==rec["signature"] and resumed["id"]=="fixture-original-active"
                assert archived_page.evaluate("k=>localStorage.getItem(k)",new_key) is None
                archived_page.evaluate("k=>{const a=JSON.parse(localStorage.getItem(k));a.lastSeen=a.start+180*60000+1000;localStorage.setItem(k,JSON.stringify(a))}",old_key)
                archived_page.reload(wait_until="domcontentloaded")
                if archived_page.locator(".archived-master-history").get_attribute("open") is None:
                    archived_page.locator(".archived-master-history > summary").click()
                original.get_by_role("button",name="View past attempt").click()
                expect(archived_page.locator("#results")).to_contain_text("Score: 1.00 / 160")
                finished=archived_page.evaluate("k=>JSON.parse(localStorage.getItem(k))",old_history)
                assert len(finished)==2 and finished[0]["signature"]==rec["signature"] and finished[0]["timing"]["durationMs"]==180*60000 and finished[1]==initial_result
                assert archived_page.evaluate("k=>localStorage.getItem(k)",new_key) is None
                finished_bytes=archived_page.evaluate("keys=>keys.map(k=>localStorage.getItem(k))",[old_key,old_history])
                archived_page.get_by_role("button",name="Back to Mock Series").click()
                old_flex_key="nursing-master-series-v1:flex:active:"+rec["path"]
                old_flex_history="nursing-master-series-v1:flex:history:"+rec["path"]
                archived_page.evaluate("""([k,signature])=>{const now=Date.now(),start=now-60*60000;localStorage.setItem(k,JSON.stringify({id:'fixture-original-flexible',mode:'flexible',signature,start,lastSeen:now,answers:{},marked:{},current:40,timing:{version:1,partial:false,questionMs:{},sectionMs:{}}}))}""",[old_flex_key,rec["signature"]])
                archived_page.reload(wait_until="domcontentloaded")
                expect(original.get_by_role("button",name="Resume flexible practice",exact=True)).to_be_visible(timeout=10000)
                expect(original.get_by_role("button",name="Flexible practice",exact=True)).to_have_count(0)
                original.get_by_role("button",name="Resume flexible practice",exact=True).click()
                expect(archived_page.locator("#exam .question>p").first).to_have_text("Question 41 of 160")
                archived_page.get_by_role("button",name="Previous Section",exact=True).click()
                expect(archived_page.locator("#exam .question>p").first).to_have_text("Question 1 of 160")
                submit_full_mock(archived_page,cancel_first=True)
                expect(archived_page.locator("#results")).to_contain_text("Flexible practice")
                assert archived_page.evaluate("k=>JSON.parse(localStorage.getItem(k))[0].mode",old_flex_history)=="flexible"
                assert archived_page.evaluate("keys=>keys.map(k=>localStorage.getItem(k))",[old_key,old_history])==finished_bytes
                archived_page.get_by_role("button",name="Back to Mock Series").click()
                replacement.get_by_role("button",name="Start Strict Simulation").click()
                acknowledge_exam_instructions(archived_page,expected_mode="Strict exam simulation")
                # The previous flexible exam left a hidden Section 1 header. Wait for
                # the new paper's persisted strict attempt before inspecting its identity.
                expect(archived_page.locator("#exam .exam-header strong")).to_be_visible()
                expect(archived_page.locator("#exam .exam-header strong")).to_have_text("Section 1 of 4")
                archived_page.wait_for_function("([k,sig])=>{const a=JSON.parse(localStorage.getItem(k));return a?.signature===sig}",arg=[new_key,v2["signature"]])
                assert archived_page.evaluate("k=>JSON.parse(localStorage.getItem(k)).signature",new_key)==v2["signature"]
                assert archived_page.evaluate("keys=>keys.map(k=>localStorage.getItem(k))",[old_key,old_history])==finished_bytes
                no_overflow(archived_page)
            finally:
                archived_ctx.close()
            print("Archived master version review and timed resume: exact old signature, unchanged history, separate new attempt and expiration passed.",flush=True)
            # Independent flexible-practice namespace and safe image rendering, using a
            # synthetic catalog/source. Published paper bytes and learner state are unchanged.
            flex_ctx=page.context.browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,reduced_motion="reduce")
            try:
                # Isolate regular-series behaviour from the independently tested special overlay.
                # Use a fixed date inside regular Mock 05's window, not the runner's wall clock.
                from datetime import datetime, timezone
                flex_ctx.route(re.compile(r".*/practice-schedule\.js(?:\?.*)?$"),lambda route:route.fulfill(content_type="application/javascript",body=held_calendar))
                flex_page=flex_ctx.new_page()
                flex_page.clock.install(time=datetime(2026,12,31,6,0,tzinfo=timezone.utc))
                weekly_path=next(r["path"] for r in records if r["number"]==5)
                flex_rec=next(r for r in records if r["number"]<5)
                asset="Chapters/Perioperative-Nursing/Assets/ibq-pilot-fixture.svg"
                fixture=exam.evaluate("""async ([path,asset])=>{const source=await(await fetch('./source-cache/'+path)).text();const line='![Simple circle with a diagonal line](../'+asset+')';const changed=source.replace(/^(- A\\..*)$/m,line+'\\n\\n$1');const b=parseBank(changed),bad=parseBank(changed.replace('../'+asset,'https://example.invalid/forbidden.svg'));if(b.items.length!==160||!b.items[0].extra.includes('!['))throw Error('Synthetic image was not parsed');return {source:changed,signature:bankSignature(b.items),badSource:changed.replace('../'+asset,'https://example.invalid/forbidden.svg'),badSignature:bankSignature(bad.items),firstId:b.items[0].id,firstKey:b.items[0].key,secondSectionKey:b.items[40].key}}""",[flex_rec["path"],asset])
                flex_version=dict(flex_rec,signature=fixture["signature"])
                flex_payload=dict(inventory)
                flex_payload["masterSeries"]=dict(masters,records=[flex_version if r["path"]==flex_rec["path"] else r for r in masters["records"]])
                flex_source={"bytes":fixture["source"]}
                flex_page.route("**/study-metrics.json",lambda route:route.fulfill(json=flex_payload))
                flex_page.route("**/source-cache/"+flex_rec["path"],lambda route:route.fulfill(content_type="text/markdown;charset=utf-8",body=flex_source["bytes"]))
                flex_page.route("**/site-catalog.json",lambda route:route.fulfill(json={"assets":[asset]}))
                flex_page.route("**/media-cache/"+asset,lambda route:route.fulfill(content_type="image/svg+xml",body='<svg xmlns="http://www.w3.org/2000/svg" width="220" height="120"><circle cx="110" cy="60" r="40" fill="none" stroke="black"/><path d="M80 90L140 30" stroke="black"/></svg>'))
                flex_page.goto(base+"master-series.html",wait_until="domcontentloaded")
                flex_card=flex_page.locator('#catalog [data-paper="'+flex_rec["path"]+'"]')
                expect(flex_card.get_by_role("button",name="Open Mock Test",exact=True)).to_be_visible(timeout=30000)
                weekly_card=flex_page.locator(f'.weekly-card-grid [data-paper="{weekly_path}"]')
                expect(weekly_card).to_have_count(1)
                expect(weekly_card.locator(".practice-window-status")).to_have_text("LIVE")
                expect(weekly_card.get_by_role("button",name="Open Mock Test",exact=True)).to_be_visible()
                weekly_card.get_by_role("button",name="Open Mock Test",exact=True).click()
                acknowledge_exam_instructions(flex_page,expected_mode="Flexible practice")
                expect(flex_page.locator("main h1")).to_have_text("Flexible practice")
                flex_page.get_by_role("button",name="Next Section",exact=True).click()
                expect(flex_page.locator("#exam .question>p").first).to_have_text("Question 41 of 160")
                flex_page.get_by_role("button",name="Previous Section",exact=True).click()
                expect(flex_page.locator("#exam .question>p").first).to_have_text("Question 1 of 160")
                flex_page.get_by_role("button",name="Save and Leave").click()
                expect(weekly_card.get_by_role("button",name="Resume flexible practice",exact=True)).to_be_visible()

                strict_key="nursing-master-series-v1:active:"+flex_rec["path"]
                strict_history="nursing-master-series-v1:history:"+flex_rec["path"]
                flex_key="nursing-master-series-v1:flex:active:"+flex_rec["path"]
                flex_history="nursing-master-series-v1:flex:history:"+flex_rec["path"]
                flex_page.evaluate("""([k,signature])=>{const now=Date.now();localStorage.setItem(k,JSON.stringify({id:'strict-untouched',signature,start:now,lastSeen:now,answers:{},marked:{},current:0}))}""",[strict_key,fixture["signature"]])
                strict_bytes=flex_page.evaluate("k=>localStorage.getItem(k)",strict_key)
                flex_card.get_by_role("button",name="Open Mock Test",exact=True).click()
                acknowledge_exam_instructions(flex_page,expected_mode="Flexible practice")
                expect(flex_page.locator("#exam")).to_be_visible(timeout=30000)
                expect(flex_page.locator("main h1")).to_have_text("Flexible practice")
                expect(flex_page.locator("#exam .exam-header strong")).to_have_text("Section 1 of 4")
                expect(flex_page.locator(".countdown-face")).to_contain_text(__import__("re").compile(r"^\d+:\d{2}$"))
                expect(flex_page.locator(".section-countdown > .clock-caption")).to_have_text("Overall time")
                assert flex_page.locator("#exam .exam-header").evaluate("""header=>{
                    const boxes=[...header.querySelectorAll('button')].map(b=>b.getBoundingClientRect());
                    const note=header.querySelector('#leave-note').getBoundingClientRect();
                    return boxes.length>=3 && boxes.every(b=>b.height>=44 && b.left>=0 && b.right<=innerWidth+1 &&
                        b.bottom<=note.top+1 && (innerWidth<=680 || Math.abs(b.top-boxes[0].top)<1));
                }""")
                visual=flex_page.locator(".question .master-image-prompt img")
                expect(visual).to_be_visible()
                expect(visual).to_have_attribute("alt","Simple circle with a diagonal line")
                assert visual.evaluate("e=>e.complete&&e.naturalWidth>0")
                no_overflow(flex_page)
                # A paused flexible attempt freezes its persisted clock, not just the displayed digits.
                pause_key="nursing-master-series-v1:flex:active:"+flex_rec["path"]
                flex_page.locator("input[name=answer][value="+fixture["firstKey"]+"]").check()
                flex_page.get_by_role("button",name="Mark for Review",exact=True).click()
                peer=flex_ctx.new_page()
                try:
                    # BrowserContext clock already applies to this peer tab.
                    peer.route("**/study-metrics.json",lambda route:route.fulfill(json=flex_payload))
                    peer.route("**/source-cache/"+flex_rec["path"],lambda route:route.fulfill(content_type="text/markdown;charset=utf-8",body=flex_source["bytes"]))
                    peer.route("**/site-catalog.json",lambda route:route.fulfill(json={"assets":[asset]}))
                    peer.route("**/media-cache/"+asset,lambda route:route.fulfill(content_type="image/svg+xml",body='<svg xmlns="http://www.w3.org/2000/svg" width="220" height="120"><circle cx="110" cy="60" r="40" fill="none" stroke="black"/></svg>'))
                    peer.goto(base+"master-series.html",wait_until="domcontentloaded")
                    peer.locator('#catalog [data-paper="'+flex_rec["path"]+'"]').get_by_role("button",name="Resume flexible practice",exact=True).click()
                    expect(peer.locator("#exam .question")).to_be_visible()
                    flex_page.clock.fast_forward(10000)
                    before_pause=flex_page.evaluate("k=>JSON.parse(localStorage.getItem(k))",pause_key)
                    # Failure to persist a pause must leave the live clock and questions available.
                    flex_page.evaluate("""k=>{const original=Storage.prototype.setItem;window.__restorePauseStorage=()=>Storage.prototype.setItem=original;Storage.prototype.setItem=function(key,val){if(key===k)throw new Error('fixture storage denial');return original.call(this,key,val)}}""",pause_key)
                    try:
                        flex_page.get_by_role("button",name="Pause Timer",exact=True).click()
                        expect(flex_page.locator("#exam .question")).to_be_visible()
                        assert flex_page.evaluate("k=>JSON.parse(localStorage.getItem(k)).pausedAt===undefined",pause_key)
                    finally:
                        flex_page.evaluate("()=>window.__restorePauseStorage()")
                    flex_page.get_by_role("button",name="Pause Timer",exact=True).click()
                    expect(flex_page.get_by_role("heading",name="Practice paused",exact=True)).to_be_visible()
                    expect(flex_page.locator("#exam .question,#exam input[name=answer],#exam .palette")).to_have_count(0)
                    # The same-origin second tab observes the stored pause and cannot answer stale questions.
                    expect(peer.get_by_role("heading",name="Practice paused",exact=True)).to_be_visible(timeout=10000)
                    expect(peer.locator("#exam .question,#exam input[name=answer],#exam .palette")).to_have_count(0)
                    paused=flex_page.evaluate("k=>JSON.parse(localStorage.getItem(k))",pause_key)
                    assert paused["id"]==before_pause["id"] and paused["start"]==before_pause["start"]
                    assert paused["answers"]==before_pause["answers"] and paused["marked"]==before_pause["marked"]
                    assert paused["clockRevision"]==1 and paused["pausedMs"]==0 and paused["pausedAt"]>=paused["start"]+10000
                    frozen=flex_page.get_by_role("timer",name="Paused time remaining").inner_text()
                    flex_page.clock.fast_forward(300000)
                    expect(flex_page.get_by_role("timer",name="Paused time remaining")).to_have_text(frozen)
                    expect(peer.get_by_role("timer",name="Paused time remaining")).to_have_text(frozen)
                finally:
                    peer.close()
                flex_page.get_by_role("button",name="Save and Leave").click()
                expect(flex_card.get_by_role("button",name="Resume paused practice",exact=True)).to_be_visible()
                flex_page.reload(wait_until="domcontentloaded")
                flex_card.get_by_role("button",name="Resume paused practice",exact=True).click()
                expect(flex_page.get_by_role("heading",name="Practice paused",exact=True)).to_be_visible()
                expect(flex_page.locator("#workspace-startup")).to_have_count(0)
                expect(flex_page.get_by_role("heading",name="Practice paused",exact=True)).to_be_focused()
                expect(flex_page.get_by_role("timer",name="Paused time remaining")).to_have_text(frozen)
                flex_page.get_by_role("button",name="Resume Timer",exact=True).click()
                expect(flex_page.locator("#exam .question>p").first).to_have_text("Question 1 of 160")
                expect(flex_page.locator("input[name=answer][value="+fixture["firstKey"]+"]")).to_be_checked()
                expect(flex_page.get_by_role("button",name="Remove Review Mark",exact=True)).to_be_visible()
                resumed=flex_page.evaluate("k=>JSON.parse(localStorage.getItem(k))",pause_key)
                assert resumed["start"]==paused["start"] and resumed["id"]==paused["id"]
                assert resumed["answers"]==paused["answers"] and resumed["marked"]==paused["marked"]
                assert resumed["clockRevision"]==2 and "pausedAt" not in resumed and resumed["pausedMs"]>=300000
                frozen_ms=paused["start"]+180*60000+paused["pausedMs"]-paused["pausedAt"]
                resumed_ms=flex_page.evaluate("k=>{const a=JSON.parse(localStorage.getItem(k));return a.start+180*60000+a.pausedMs-Math.max(Date.now(),a.lastSeen)}",pause_key)
                assert 0<=frozen_ms-resumed_ms<3000, "Pause/resume must preserve the remaining duration"
                no_overflow(flex_page)
                flex_page.get_by_role("button",name="Next Section",exact=True).click()
                expect(flex_page.locator("#exam .question>p").first).to_have_text("Question 41 of 160")
                expect(flex_page.get_by_role("button",name="Previous Question",exact=True)).to_be_enabled()
                wrong=next(k for k in "ABCD" if k!=fixture["secondSectionKey"])
                flex_page.locator("input[name=answer][value="+wrong+"]").check()
                flex_page.get_by_role("button",name="Next Section",exact=True).click()
                expect(flex_page.locator("#exam .question>p").first).to_have_text("Question 81 of 160")
                flex_page.get_by_role("button",name="Previous Section",exact=True).click()
                expect(flex_page.locator("#exam .question>p").first).to_have_text("Question 41 of 160")
                expect(flex_page.locator("input[name=answer][value="+wrong+"]")).to_be_checked()
                flex_page.get_by_role("button",name="Previous Question",exact=True).click()
                expect(flex_page.locator("#exam .question>p").first).to_have_text("Question 40 of 160")
                flex_page.get_by_role("button",name="Next Question",exact=True).click()
                expect(flex_page.locator("#exam .question>p").first).to_have_text("Question 41 of 160")
                flex_page.get_by_role("button",name="Previous Section",exact=True).click()
                expect(flex_page.locator("#exam .question>p").first).to_have_text("Question 1 of 160")
                expect(flex_page.locator("input[name=answer][value="+fixture["firstKey"]+"]")).to_be_checked()
                flex_page.get_by_role("button",name="Save and Leave").click()
                flex_page.evaluate("k=>{const a=JSON.parse(localStorage.getItem(k));a.lastSeen=a.start+46*60000;localStorage.setItem(k,JSON.stringify(a))}",flex_key)
                flex_page.reload(wait_until="domcontentloaded")
                flex_card.get_by_role("button",name="Resume flexible practice",exact=True).click()
                expect(flex_page.locator("#exam .exam-header strong")).to_have_text("Section 1 of 4")
                expect(flex_page.locator("#exam .question>p").first).to_have_text("Question 1 of 160")
                expect(flex_page.locator("input[name=answer][value="+fixture["firstKey"]+"]")).to_be_checked()
                submit_full_mock(flex_page,cancel_first=True)
                expect(flex_page.locator("#results")).to_contain_text("Score: 0.67 / 160")
                expect(flex_page.locator("#results")).to_contain_text("Flexible practice")
                verify_result_share(flex_page,"Score: 0.67 / 160","Flexible practice",native=False)
                saved_flex=flex_page.evaluate("k=>JSON.parse(localStorage.getItem(k))[0]",flex_history)
                assert saved_flex["mode"]=="flexible" and "sectionElapsedMs" not in saved_flex["timing"] and saved_flex["outcome"]["correct"]==1
                assert flex_page.evaluate("k=>localStorage.getItem(k)",strict_key)==strict_bytes
                assert flex_page.evaluate("k=>localStorage.getItem(k)",strict_history) is None
                flex_page.locator('.answer-review-card[data-question="1"] summary').click()
                expect(flex_page.locator('.answer-review-card[data-question="1"] .master-image-prompt img')).to_be_visible()
                no_overflow(flex_page)
                flex_page.get_by_role("button",name="Back to Mock Series").click()
                flex_card.locator(".flexible-history summary").click()
                flex_card.locator(".flexible-history .master-history-body>button").first.click()
                expect(flex_page.locator("#results")).to_contain_text("Score: 0.67 / 160")
                # Explicit conversion preserves strict answers, ID, time and history.
                flex_page.locator("#results").get_by_role("button",name="Back to Mock Series").click()
                flex_page.evaluate("""([k,signature])=>{const now=Date.now();localStorage.setItem(k,JSON.stringify({id:'convert-me',signature,start:now-60000,lastSeen:now,answers:{},marked:{},current:0}))}""",[strict_key,fixture["signature"]])
                flex_page.reload(wait_until="domcontentloaded")
                flex_card.get_by_role("button",name="Resume timed attempt").click()
                expect(flex_page.get_by_role("button",name="Pause Timer",exact=True)).to_have_count(0)
                flex_page.locator("input[name=answer][value="+fixture["firstKey"]+"]").check()
                before=flex_page.evaluate("k=>JSON.parse(localStorage.getItem(k))",strict_key)
                flex_page.get_by_role("button",name="Switch to Flexible Practice").click()
                flex_page.locator("dialog.exam-action-dialog[open]").get_by_role("button",name="Switch Mode",exact=True).click()
                expect(flex_page.locator("main h1")).to_have_text("Flexible practice")
                after=flex_page.evaluate("k=>JSON.parse(localStorage.getItem(k))",flex_key)
                assert after["id"]==before["id"] and after["start"]==before["start"] and after["answers"]==before["answers"]
                assert flex_page.evaluate("k=>JSON.parse(localStorage.getItem(k)).convertedToFlexible",strict_key)
                flex_page.get_by_role("button",name="Next Section").click()
                expect(flex_page.locator("#exam .question>p").first).to_have_text("Question 41 of 160")
                flex_page.get_by_role("button",name="Previous Section").click()
                expect(flex_page.locator("input[name=answer][value="+fixture["firstKey"]+"]")).to_be_checked()
                flex_page.get_by_role("button",name="Pause Timer",exact=True).click()
                expect(flex_page.get_by_role("heading",name="Practice paused",exact=True)).to_be_visible()
                flex_page.clock.fast_forward(60000)
                flex_page.get_by_role("button",name="Resume Timer",exact=True).click()
                expect(flex_page.locator("#exam .question")).to_be_visible()
                final_remaining=flex_page.evaluate("k=>{const a=JSON.parse(localStorage.getItem(k));return a.start+180*60000+a.pausedMs-Math.max(Date.now(),a.lastSeen)}",flex_key)
                assert final_remaining>0
                flex_page.clock.fast_forward(int(final_remaining)+1000)
                acknowledge_mock_completion(flex_page,"#results")
                expect(flex_page.locator("#results")).to_be_visible()
                expired=flex_page.evaluate("k=>JSON.parse(localStorage.getItem(k))[0]",flex_history)
                assert expired["id"]==after["id"] and expired["timing"]["durationMs"]==180*60000
                assert expired["pausedMs"]>=60000 and "pausedAt" not in expired
                flex_page.get_by_role("button",name="Back to Mock Series").click()
                strict_bytes=flex_page.evaluate("k=>localStorage.getItem(k)",strict_key)
                # A syntactically parseable external image must be rejected before any attempt writes.
                flex_payload["masterSeries"]=dict(masters,records=[dict(flex_rec,signature=fixture["badSignature"]) if r["path"]==flex_rec["path"] else r for r in masters["records"]])
                flex_source["bytes"]=fixture["badSource"]
                flex_bytes=flex_page.evaluate("k=>localStorage.getItem(k)",flex_key)
                flex_page.reload(wait_until="domcontentloaded")
                flex_card.get_by_role("button",name="Open Mock Test",exact=True).click()
                acknowledge_exam_instructions(flex_page,expected_mode="Flexible practice")
                expect(flex_page.locator("#status")).to_contain_text("unsupported image prompt",timeout=10000)
                assert flex_page.evaluate("k=>localStorage.getItem(k)",flex_key)==flex_bytes
                assert flex_page.evaluate("k=>localStorage.getItem(k)",strict_key)==strict_bytes
            finally:
                flex_ctx.close()
            print("Flexible practice: persistent pause/reload, cross-tab guards, storage failure, separate result keys, immediate section navigation, persistent overall timer, image prompt allowlist/review and strict state isolation passed.",flush=True)
    finally:
        ctx.close()


def verify_mission_goal(page, inventory):
    goal=inventory["missionGoal"]
    master=inventory.get("masterSeries", {})
    active=sum(inventory["totals"][k] for k in ("mcq","mock","pyq","imported","embedded"))+master.get("slots",0)
    records=[r for c in inventory["chapters"] for r in c["records"]]+master.get("records",[])
    scoreable=sum(r["scoreable"] for r in records)
    parser_keys=len(set(k for r in records for k in r["questionKeys"]))
    distinct=goal["distinctStems"]
    assert goal["targetQuestions"]==48000 and goal["activeSlots"]==active
    assert goal["scoreableOccurrences"]==scoreable and goal["distinctParserKeys"]==parser_keys
    assert 0<=distinct<=scoreable<=active
    assert goal["remainingQuestions"]==max(0,48000-distinct)
    assert abs(goal["completionPercent"]-distinct*100/48000)<=0.0050001
    # Publication mission is internal inventory, not personal study progress.
    expect(page.locator("#mission-goal")).to_have_count(0)
    expect(page.locator("#metrics-status")).to_be_hidden()
    streak=page.locator("#metrics .metrics-streak")
    expect(streak).to_be_visible()
    # Metrics presents the actual civil-year activity, not the duplicate seven-day Home row.
    expect(streak.locator(".streak-day")).to_have_count(0)
    expect(streak.locator(".streak-check-in")).to_have_count(0)
    expect(streak.locator(".streak-stat")).to_have_count(3)
    year=streak.locator(".streak-year-scroll")
    expect(year).to_be_visible()
    expect(year).to_have_attribute("tabindex","0")
    expected=page.evaluate("() => NursingStreak.getStudyActivityYear({routine:loadRoutine()})")
    assert len(expected["days"]) in (365,366)
    assert expected["start"]==str(expected["year"])+"-01-01"
    assert expected["end"]==str(expected["year"])+"-12-31"
    expect(streak.locator(".streak-year-count")).to_have_text(str(expected["studiedDays"])+" / "+str(len(expected["days"])))
    expect(year.locator(".streak-year-day")).to_have_count(len(expected["days"]))
    expect(year.locator(".streak-year-day[data-status=done]")).to_have_count(expected["studiedDays"])
    expect(year.locator(".streak-year-day[data-status=future]")).to_have_count(sum(d["future"] for d in expected["days"]))
    expect(year.locator(".streak-year-day[aria-current=date]")).to_have_attribute("data-day",expected["today"])
    assert year.locator(".streak-year-day").evaluate_all("(els)=>els.map(el=>el.dataset.day)") == [d["day"] for d in expected["days"]]
    assert year.locator(".streak-year-months span").all_text_contents()==["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    assert year.locator(".streak-year-day[data-status=done]").evaluate_all("(els)=>els.every(el=>el.querySelector('.streak-year-mark').textContent==='✓')")
    assert year.evaluate("(el)=>el.clientWidth<=el.closest('.metrics-streak').clientWidth+1 && getComputedStyle(el).overflowX==='auto'")
    assert year.evaluate("(el)=>el.querySelector('.streak-year-chart').getBoundingClientRect().width>=el.clientWidth-8")
    if year.evaluate("(el)=>el.clientWidth>=770"):
        assert year.evaluate("(el)=>el.scrollWidth<=el.clientWidth+1")
    assert year.locator(".streak-year-day").first.get_attribute("title")
    picker=streak.locator(".streak-year-select")
    expect(picker).to_have_value(str(expected["year"]))
    if page.viewport_size and page.viewport_size["width"]<600:
        assert year.evaluate("(el)=>el.scrollWidth>el.clientWidth")
        year.evaluate("(el)=>el.scrollLeft=0")
        assert year.evaluate("(el)=>el.scrollLeft===0")
        year.evaluate("(el)=>el.scrollLeft=el.scrollWidth")
        assert year.evaluate("(el)=>el.scrollLeft>0")
    # Previous-year navigation is read-only and restores the current-year view.
    prior=page.evaluate("(y)=>NursingStreak.getStudyActivityYear({routine:loadRoutine(),year:y})",expected["year"]-1)
    picker.select_option(str(prior["year"]))
    expect(year.locator(".streak-year-day").first).to_have_attribute("data-day",prior["start"])
    expect(year.locator(".streak-year-day[aria-current=date]")).to_have_count(0)
    expect(year.locator(".streak-year-day[data-status=future]")).to_have_count(0)
    expect(streak.locator(".streak-year-count")).to_have_text(str(prior["studiedDays"])+" / "+str(len(prior["days"])))
    picker.select_option(str(expected["year"]))
    expect(year.locator(".streak-year-day[aria-current=date]")).to_have_attribute("data-day",expected["today"])
    expect(page.locator("#metrics-totals [data-category=videos] [data-pending-videos]")).to_have_text("Unwatched videos →")
    expect(page.locator("#metrics-totals [data-category=videos]").get_by_role("link",name="All videos")).to_be_visible()
    expect(page.locator("#metrics-totals .metric-tile")).to_have_count(5)
    # Metrics reports the same full-vs-mini split as the chapter Library, both
    # inside the selected chapter and across the whole catalog.
    selected=page.locator("#metrics-chapter").input_value()
    for scope in dict.fromkeys((selected,"","Respiratory-System")):
        page.evaluate("""scope=>{const e=document.getElementById('metrics-chapter');e.value=scope;e.dispatchEvent(new Event('change'))}""",scope)
        records=[r for c in inventory["chapters"] if not scope or c["id"]==scope for r in c["records"] if r["category"]=="mock" and r["slots"] and inventory["resources"].get(r["path"],{}).get("type")=="Mock test" and not inventory["resources"].get(r["path"],{}).get("draft")]
        full=[r for r in records if "/Mock-Tests/" in r["path"]]
        mini=[r for r in records if "/Mock-Tests/" not in r["path"]]
        tile=page.locator('#metrics-totals [data-category=mock]')
        expect(tile.locator('strong')).to_have_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",len(full)))
        expect(tile.locator('.mock-question-total')).to_have_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",sum(r["slots"] for r in full))+(" question" if sum(r["slots"] for r in full)==1 else " questions"))
        if mini:
            expect(tile.locator('.mock-mini-total')).to_have_text(page.evaluate("(ns)=>ns[0].toLocaleString('en-IN')+(ns[0]===1?' mini mock':' mini mocks')+' · '+ns[1].toLocaleString('en-IN')+(ns[1]===1?' question':' questions')",[len(mini),sum(r["slots"] for r in mini)]))
        else:
            expect(tile.locator('.mock-mini-total')).to_have_count(0)
    page.evaluate("""scope=>{const e=document.getElementById('metrics-chapter');e.value=scope;e.dispatchEvent(new Event('change'))}""",selected)


def expand_chapter(page, kind="metric"):
    card=page.locator(".metric-chapter" if kind=="metric" else ".completion-chapter").first
    expect(card).to_be_visible(timeout=30000)
    if card.get_attribute("open") is None:
        card.locator(":scope > summary").click()
    return card

def expand_folders(page, kind="metric", only=None):
    card=expand_chapter(page,kind)
    groups=card.locator(".metric-category" if kind=="metric" else ".completion-category")
    expect(groups.first).to_be_visible()
    for group in groups.all():
        if only is None or group.get_attribute("data-kind")==only:
            if group.get_attribute("open") is None:
                group.locator(":scope > summary").click()
    return card

def verify_railway_native_mock(browser):
    data=json.loads((site/"railway-catalog.json").read_bytes())
    mock=data["mocks"][0]
    questions={q["id"]:q for q in data["questions"]}
    q1,q2=(questions[i] for i in mock["questionIds"][:2])
    route=base+"railway/mock-tests/"+mock["id"]+"/"
    for width,height in [(1440,900),(430,932),(390,844),(320,720)]:
        with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce") as context:
            p=context.new_page()
            p.goto(route+"result/",wait_until="domcontentloaded")
            expect(p.get_by_text("No matching completed result is saved on this device.",exact=False)).to_be_visible(timeout=30000)
            assert p.evaluate("localStorage.getItem('justmockai-exam:railway:attempts:v1')") is None
            p.goto(base+"exams.html?exam=railway&mocks=1",wait_until="domcontentloaded")
            expect(p.get_by_role("heading",name="RRB Group D · Level 1",exact=True)).to_be_visible(timeout=30000)
            assert p.url==base+"railway/mock-tests/"
            rail_series=p.locator(".railway-mock-series.mock-series-premium")
            expect(rail_series.locator("[data-schedule-section=available] .exam-series-card")).to_have_count(len(data["mocks"]))
            rail_card=rail_series.locator(".exam-series-card").filter(has=p.locator(f'a[href$="/{mock["id"]}/"]'))
            expect(rail_card.locator(".mock-difficulty-badge")).to_have_count(1)
            expect(rail_card.locator(".exam-series-card-meta")).to_contain_text("90 min")
            expect(rail_series.locator("[data-schedule-section=live],[data-schedule-section=upcoming],.practice-window-countdown")).to_have_count(0)
            open_series=rail_card.get_by_role("link",name="Open Mock Test",exact=True)
            expect(open_series).to_be_visible()
            assert open_series.bounding_box()["height"]>=44
            assert rail_card.evaluate("e=>parseFloat(getComputedStyle(e).borderRadius)>=14")
            if width>=701 and len(data["mocks"])==1:
                assert abs(rail_card.bounding_box()["width"]-rail_card.locator("..").bounding_box()["width"])<=2
            assert open_series.evaluate("e=>e.href")==route
            if width<701:
                assert open_series.bounding_box()["y"]+open_series.bounding_box()["height"] <= p.locator("#exam-navigation").bounding_box()["y"]+1
            expect(rail_series.locator(".series-study-tools")).to_be_visible()
            expect(rail_series.get_by_role("link",name="My Progress",exact=False)).to_be_visible()
            expect(rail_series.get_by_role("link",name="Resume study",exact=False)).to_be_visible()
            difficulty=rail_series.get_by_role("combobox",name="Mock difficulty")
            difficulty.select_option("L6")
            expect(rail_card).to_be_hidden()
            expect(rail_series.get_by_text("No mock tests match this difficulty.")).to_be_visible()
            difficulty.select_option("all")
            expect(rail_card).to_be_visible()
            no_overflow(p)
            import os
            screenshot_dir=os.environ.get("MOCK_SERIES_SCREENSHOTS")
            if screenshot_dir:
                Path(screenshot_dir).mkdir(parents=True,exist_ok=True)
                p.screenshot(path=str(Path(screenshot_dir)/f"railway-full-series-{width}.png"),animations="disabled")
            assert p.evaluate("localStorage.getItem('justmockai-exam:railway:attempts:v1')") is None
            p.goto(route,wait_until="domcontentloaded")
            p.evaluate("""()=>{localStorage.setItem('nursing-last','fixture nursing');localStorage.setItem('sarkaripe-exam:ssc:attempts:v1','fixture ssc')}""")
            open_test=p.get_by_role("button",name="Open Mock Test",exact=True)
            expect(open_test).to_be_disabled(timeout=30000)
            facts=p.locator(".ssc-mock-landing-facts")
            expect(facts.locator("span")).to_have_count(4)
            assert facts.evaluate("e=>getComputedStyle(e).display==='flex'&&parseFloat(getComputedStyle(e).gap)>=6")
            assert p.get_by_role("combobox",name="Question language").bounding_box()["height"]>=44
            no_overflow(p)
            p.get_by_role("combobox",name="Question language").select_option("bilingual_en_hi")
            expect(open_test).to_be_enabled()
            open_test.click()
            acknowledge_exam_instructions(p,expected_mode="Strict exam simulation")
            expect(p.locator(".ssc-mock-number")).to_have_count(100)
            assert p.locator(".ssc-mock-layout").evaluate("e=>getComputedStyle(e).display==='grid'")
            assert p.locator(".ssc-mock-palette").evaluate("e=>getComputedStyle(e).display==='grid'")
            assert p.locator(".ssc-practice-options").evaluate("e=>getComputedStyle(e).display==='grid'")
            no_overflow(p)
            expect(p.locator("#ssc-mock-section-timer")).to_have_count(0)
            expect(p.locator(".ssc-mock-stem")).to_contain_text(q1["text"])
            expect(p.locator(".ssc-mock-stem")).to_contain_text(q1["translations"]["hi"]["text"])
            p.locator("input[name=ssc-mock-choice]").nth(q1["answer"]).check()
            p.get_by_role("combobox",name="Question language").select_option("hi")
            expect(p.locator(".ssc-mock-stem")).to_have_text(q1["translations"]["hi"]["text"])
            expect(p.locator("input[name=ssc-mock-choice]").nth(q1["answer"])).to_be_checked()
            p.get_by_role("button",name="Next Question",exact=True).click()
            p.locator("input[name=ssc-mock-choice]").nth((q2["answer"]+1)%4).check()
            submit_full_mock(p)
            expect(p.locator("#ssc-mock-result")).to_be_visible(timeout=30000)
            expect(p.locator("#ssc-mock-result")).to_have_attribute("data-right","1")
            expect(p.locator("#ssc-mock-result")).to_have_attribute("data-wrong","1")
            expect(p.locator("#ssc-mock-result")).to_have_attribute("data-blank","98")
            assert p.locator(".ssc-mock-result-grid").evaluate("e=>getComputedStyle(e).display==='grid'")
            assert p.url==route+"result/"
            assert p.evaluate("JSON.parse(localStorage.getItem('justmockai-exam:railway:attempts:v1'))[0].result.scoreThirds")==2
            before=p.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")
            p.reload(wait_until="domcontentloaded")
            expect(p.locator("#ssc-mock-result")).to_be_visible(timeout=30000)
            assert p.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")==before
            p.get_by_role("combobox",name="Question language").select_option("en")
            assert p.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")==before
            assert before["nursing-last"]=="fixture nursing" and before["sarkaripe-exam:ssc:attempts:v1"]=="fixture ssc"
            no_overflow(p)
            # Known published papers from Resume use their exact native result paths; private IDs never appear in URLs.
            p.get_by_role("link",name="Back to Mock Series",exact=True).click()
            p.goto(base+"exams.html?exam=railway&resume=1",wait_until="domcontentloaded")
            entry=p.locator(".recent-card").filter(has_text="Completed mock result")
            expect(entry).to_be_visible(timeout=30000)
            expect(entry).to_have_attribute("href","./railway/mock-tests/"+mock["id"]+"/result/")
            entry.click()
            expect(p.locator("#ssc-mock-result")).to_be_visible(timeout=30000)
            assert p.url==route+"result/"

def verify_exam_switcher(browser):
    manifest=json.loads((site/'ssc-data/v2/manifest.json').read_bytes())
    railway_manifest=json.loads((site/"railway-manifest.json").read_bytes())
    practice_chapters=[c for c in manifest['chapters'] if c['practiceCount']>0]
    expected_chapter_ids={c['id'] for c in practice_chapters}
    expected_study_areas=len({c['subject'] for c in practice_chapters})
    assert expected_chapter_ids and expected_study_areas
    expected_ssc_series=len({m['seriesId'] for m in manifest['mocks']})
    assert expected_ssc_series and manifest['questionCount']==manifest['practiceQuestionCount']+manifest['mockQuestionCount']
    for width,height in [(1440,900),(390,844),(320,720)]:
        with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce") as context:
            page=context.new_page()
            route_diagnostics=[]
            page.on("console",lambda message: route_diagnostics.append(f"console {message.type}: {message.text}") if message.type in ("error","warning") else None)
            page.on("pageerror",lambda error: route_diagnostics.append(f"pageerror: {error}"))
            page.on("requestfailed",lambda request: route_diagnostics.append(f"requestfailed: {request.url} ({request.failure})"))
            page.goto(base,wait_until="domcontentloaded")
            expect(page.locator("html")).to_have_attribute("data-exam","all")
            expect(page.get_by_role("heading",name="Choose your exam")).to_be_visible(timeout=30000)
            nav=page.get_by_role("navigation",name="Main navigation")
            expect(nav.get_by_role("link",name="Library",exact=True)).to_have_count(0)
            expect(nav.get_by_role("link",name="Mock series",exact=True)).to_have_count(0)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),"Shared home overflow"
            expected=page.evaluate("async()=> (await (await fetch('./study-metrics.json')).json()).missionGoal.distinctParserKeys")
            expect(page.locator(".exam-family-count[data-family=nursing]")).to_be_visible()
            assert page.locator(".exam-family-count[data-family=nursing]").inner_text().replace(",","")==str(expected)+" questions"
            selector=page.get_by_role("combobox",name="Switch exam")
            assert selector.bounding_box()["width"] >= (90 if width<600 else 135),"Exam selector is too narrow"
            expect(selector.locator("option")).to_have_text(["All exams","SSC","Railway","Nursing"])
            expect(page.locator(".exam-chooser-grid .exam-family-count")).to_have_count(3)
            assert page.locator(".exam-chooser-grid .exam-family-count").evaluate_all("nodes=>nodes.map(n=>n.dataset.family)")==["ssc","railway","nursing"]
            for name in ("Open Nursing","Open SSC","Open Railway"):
                action=page.get_by_role("link",name=__import__("re").compile("^"+name))
                expect(action).to_be_visible()
                assert action.bounding_box()["height"] >= 40
                assert action.evaluate("a=>getComputedStyle(a,'::before').backgroundColor===getComputedStyle(a).getPropertyValue('--ds-action').trim()||getComputedStyle(a,'::before').backgroundColor!=='rgba(0, 0, 0, 0)'"),"Chooser CTA missing primary accent"
            expect(page.locator(".exam-chooser-grid .chapter[href]")).to_have_count(0)
            expect(page.locator(".exam-overview-stats")).to_have_count(0)
            expect(page.locator(".exam-chooser-grid img.ts-family-image")).to_have_count(3)
            page.wait_for_function("""()=>[...document.querySelectorAll('.exam-chooser-grid img.ts-family-image')].every(img=>img.complete&&img.naturalWidth>0&&img.alt==='')""")
            expect(page.get_by_text("Questions solved today",exact=True)).to_be_visible()
            expect(page.get_by_text("Daily study streak",exact=True)).to_be_visible()
            expect(page.locator(".exam-family-count[data-family=ssc]")).to_have_text(f"{manifest['questionCount']:,} questions")
            # Railway is a separate validated family; discovery must not create an attempt.
            expect(page.get_by_role("link",name="Open Railway ›",exact=True)).to_be_visible()
            expect(page.locator(".exam-family-count[data-family=railway]")).to_have_text(f"{railway_manifest['questionCount']:,} questions")
            saved_before=page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")
            selector.select_option("railway")
            expect(page.locator("html")).to_have_attribute("data-exam","railway")
            expect(page.get_by_role("heading",name="Railway preparation",exact=True)).to_be_visible()
            expect(page.locator("meta[name=robots][content*=noindex]")).to_have_count(0)
            expect(page.locator("link[rel=canonical]")).to_have_attribute("href","https://www.justmockai.com/railway/")
            expect(page.locator(".ssc-native-guide-disclosure")).to_be_visible()
            expect(page.locator("h1:visible")).to_have_count(1)
            page.get_by_role("navigation",name="Main navigation").get_by_role("link",name="Mock series",exact=True).click()
            expect(page.get_by_role("heading",name="RRB Group D · Level 1",exact=True)).to_be_visible()
            expect(page.locator(".railway-mock-series .exam-series-card")).to_have_count(len(railway_manifest["mocks"]))
            for card in page.locator(".railway-mock-series .exam-series-card").all():
                expect(card).to_contain_text("90 min")
            expect(page.locator("meta[name=robots][content*=noindex]")).to_have_count(0)
            expect(page.locator("link[rel=canonical]")).to_have_attribute("href","https://www.justmockai.com/railway/mock-tests/")
            expect(page.locator(".ssc-native-guide-disclosure")).to_be_visible()
            expect(page.locator("h1:visible")).to_have_count(1)
            # Query variants and private result/paper routes remain private to indexing.
            if width==390:
                page.goto(base+"railway/mock-tests/?mock=rrb-level1-cen09-2025-cbt-mock-01",wait_until="domcontentloaded")
                expect(page.locator("meta[name=robots]")).to_have_attribute("content","noindex, follow")
                expect(page.locator("link[rel=canonical]")).to_have_attribute("href","https://www.justmockai.com/railway/mock-tests/")
                page.goto(base+"railway/mock-tests/",wait_until="domcontentloaded")
                expect(page.locator(".railway-mock-series .exam-series-card")).to_have_count(len(railway_manifest["mocks"]))
                expect(page.locator(".ssc-native-guide-disclosure")).to_be_visible()
            assert page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")==dict(saved_before,**{"sarkaripe-exam-v1":"railway"})
            page.get_by_role("combobox",name="Switch exam").select_option("all")
            expect(page.locator(".exam-chooser-grid img.ts-family-image")).to_have_count(3)
            # Cross-exam discovery uses real active records and remains read-only.
            page.get_by_role("navigation",name="Main navigation").get_by_role("link",name="Test series",exact=True).click()
            expect(page.get_by_role("heading",name="Test series",exact=True)).to_be_visible(timeout=30000)
            expected_mains=page.evaluate("""async()=>{const data=await (await fetch('./study-metrics.json')).json();return new Set(data.masterSeries.records.filter(r=>r.profile==='norcet-mains-practice'&&r.scoreable===160).map(r=>r.path)).size}""")
            mains=page.locator(".ts-card[data-series-id=norcet-mains-practice]")
            expect(mains).to_be_visible()
            expect(mains.locator(".ts-description").first).to_have_text("NORCET 12 2027 preparation")
            expect(mains.locator(".ts-state")).to_have_text("Free")
            chapter_mocks=page.locator('[data-chapter-mock-family="nursing"]')
            published_chapter_mocks=page.evaluate("""async()=>{const d=await (await fetch('./study-metrics.json')).json();return new Set(d.chapters.flatMap(c=>c.records.filter(r=>/^Chapters\\/[^/]+\\/Mock-Tests\\//.test(r.path)&&r.category==='mock'&&r.slots>0&&d.resources[r.path]?.type==='Mock test'&&!d.resources[r.path].draft).map(r=>r.path))).size}""")
            assert published_chapter_mocks>0
            expect(chapter_mocks).to_contain_text(str(published_chapter_mocks)+" published chapter-wise mock")
            expect(chapter_mocks.get_by_role("link",name="Explore Nursing chapters ›")).to_be_visible()
            expect(chapter_mocks.get_by_role("link",name="Explore Nursing chapters ›")).to_have_attribute("href","./nursing/")
            expect(page.locator("[data-upcoming-family]")).to_have_count(3)
            expect(page.locator('[data-upcoming-family="railway"]')).to_contain_text("RRB Group D (Level 1)")
            expect(page.locator('[data-upcoming-family="railway"]')).to_contain_text("Coming soon")
            expect(page.locator('[data-upcoming-family="railway"] a,[data-upcoming-family="railway"] button')).to_have_count(0)
            expect(page.locator(".ts-heading")).to_contain_text("2027")
            expect(page.locator(".ts-filter")).to_have_text(["All exams","SSC","Railway","Nursing"])
            # A detached real catalog render exercises partial and completely unavailable inventories without modifying learner state.
            outage=page.evaluate("""()=>{
              const host=document.createElement('div'),api=window.SarkariPeTestCatalog;
              const missing={f:{id:'ssc',name:'SSC',adapter:'manifest'},loaded:false},
                    known={f:{id:'nursing',name:'Nursing',adapter:'legacy-nursing'},loaded:true,data:{masterSeries:{records:[{profile:'norcet-mains-practice',scoreable:160,path:'fixture'}]}}};
              api.render(host,[missing,known]);
              const partial={status:host.querySelector('.ts-result').textContent,cards:host.querySelectorAll('.ts-card').length};
              host.querySelector('[data-family=ssc]').click();
              const selected={status:host.querySelector('.ts-result').textContent,message:host.querySelector('.empty-state').textContent,cards:host.querySelectorAll('.ts-card').length};
              api.render(host,[missing]);
              return {partial,selected,single:host.querySelector('.ts-result').textContent};
            }""")
            assert outage["partial"]["cards"]==1 and "from loaded exams" in outage["partial"]["status"] and "temporarily unavailable" in outage["partial"]["status"],outage
            assert outage["selected"]["cards"]==0 and outage["selected"]["status"]=="Mock test inventory temporarily unavailable" and "temporarily unavailable" in outage["selected"]["message"],outage
            assert outage["single"]=="Mock test inventory temporarily unavailable",outage

            families=page.locator(".ts-card .ts-family").all_text_contents()
            assert families and set(families)=={"SSC","Railway","Nursing"} and families==sorted(families,key=lambda x:{"SSC":0,"Railway":1,"Nursing":2}[x]), families
            expect(mains.locator("img.ts-family-image")).to_have_count(1)
            page.wait_for_function("""()=>[...document.querySelectorAll('.ts-card img.ts-family-image')].every(img=>img.complete&&img.naturalWidth>0&&img.alt==='')""")
            expect(mains.locator(".ts-fact strong").first).to_have_text(str(expected_mains))
            expect(mains.get_by_role("link",name="Open Series ›")).to_be_visible()
            expect(page.locator(".ts-card[data-status=upcoming] .ts-open")).to_have_count(0)
            expect(page.locator(".ts-card[data-status=upcoming]")).to_have_count(0)
            expected_series=page.evaluate("""async()=>{const data=await (await fetch(\'./study-metrics.json\')).json();return new Set(data.masterSeries.records.map(r=>r.profile)).size}""")
            expect(page.locator(".ts-result")).to_have_text(str(expected_series+expected_ssc_series+1)+" available series")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),"Test-series catalog overflow"
            if width<600: assert mains.locator(".ts-open").bounding_box()["height"]>=44,"Catalog CTA target too small"
            page.get_by_role("button",name="Railway",exact=True).click()
            expect(page.locator(".ts-card")).to_have_count(1)
            expect(page.locator(".ts-result")).to_have_text("1 available series")
            expect(page.locator(".ts-card[data-series-id=rrb-level1-cen09-2025-cbt] .ts-open")).to_have_attribute("href","./railway/mock-tests/")
            expect(page.locator('[data-upcoming-family="railway"]')).to_be_visible()
            expect(page.locator('[data-chapter-mocks]')).to_be_hidden()
            expect(page.locator("[data-upcoming-family]")).to_have_count(1)
            page.get_by_role("button",name="SSC",exact=True).click()
            expect(page.locator(".ts-card[data-series-id=norcet-mains-practice]")).to_have_count(0)
            expect(page.locator(".ts-result")).to_have_text(f"{expected_ssc_series} available series")
            expect(page.locator('[data-chapter-mock-family="nursing"]')).to_have_count(0)
            expect(page.locator('[data-chapter-mock-family="ssc"]')).to_contain_text("Separate chapter-wise mock tests are not published yet")
            cgl=page.locator(".ts-card[data-series-id=cgl-2026-tier1]")
            expect(cgl).to_be_visible()
            expect(cgl).to_contain_text("SSC CGL Tier I")
            expect(cgl.locator(".ts-description").first).to_have_text("SSC CGL 2027 preparation")
            expect(cgl.locator(".ts-state")).to_have_text("Free")
            expect(page.locator(".ts-card .practice-window")).to_have_count(0)
            page.get_by_role("searchbox",name="Search test series").fill("2027")
            expect(page.locator(".ts-card")).to_have_count(expected_ssc_series)
            for term in ("free", "mock", "practice", "mock test"):
                page.get_by_role("searchbox",name="Search test series").fill(term)
                expect(page.locator(".ts-card")).to_have_count(expected_ssc_series)
            expect(cgl).to_contain_text("100")
            expect(cgl).to_contain_text("60 min")
            expect(cgl.get_by_role("link",name="Open Series ›")).to_have_attribute("href","./ssc/mock-tests/cgl-2026-tier1/")
            expect(page.get_by_role("link",name="Practise SSC questions")).to_have_count(0)
            page.get_by_role("searchbox",name="Search test series").fill("CGL")
            expect(page.locator(".ts-card")).to_have_count(1)
            page.get_by_role("searchbox",name="Search test series").fill("no-such-published-series-fixture")
            expect(page.locator(".ts-card")).to_have_count(0)
            expect(page.get_by_text("No published series match this search.",exact=True)).to_be_visible()
            page.get_by_role("navigation",name="Main navigation").get_by_role("link",name="Home",exact=True).click()
            expect(page.locator(".exam-family-count[data-family=ssc]")).to_have_text(f"{manifest['questionCount']:,} questions",timeout=30000)
            fixture=page.evaluate("""p=>{const saved=JSON.stringify([{path:p,stem:'Existing saved question fixture'}]), recent=JSON.stringify([{path:p}]);localStorage.setItem('nursing-marks-v1',saved);localStorage.setItem('nursing-recent-v1',recent);localStorage.setItem('nursing-completion-v1','{}');const day=localDay(),routine=JSON.stringify({days:{[day]:{[p]:['fixture-one','fixture-two']}},banks:{},outcomes:{[day]:{[p]:{'fixture-one':'correct','fixture-two':'incorrect'}}}});localStorage.setItem('nursing-routine-v1',routine);return {saved,recent,routine}}""",sample)
            page.reload(wait_until="domcontentloaded")
            expect(page.get_by_text("Existing saved question fixture",exact=True)).to_be_visible(timeout=30000)
            expect(page.locator(".exam-personal-activity .exam-daily-total strong")).to_have_text("2")
            expect(page.get_by_text("2 answers recorded across all study days",exact=True)).to_be_visible()
            expect(page.get_by_role("link",name="Practise saved question ›")).to_have_attribute("href",__import__("re").compile(r"session=saved"))
            page.get_by_role("combobox",name="Switch exam").select_option("ssc")
            expect(page.locator("html")).to_have_attribute("data-exam","ssc")
            expect(page.get_by_role("heading",name="SSC Preparation")).to_be_visible()
            expect(page.get_by_text("Existing saved question fixture",exact=True)).to_have_count(0)
            expect(page.locator("#daily-study .daily-total strong")).to_have_text("0 MCQs")
            expect(page.locator(".hero-mock-series")).to_contain_text(f"{len(manifest['mocks'])} published tests")
            expect(page.locator(".ssc-hero-description")).to_contain_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",manifest['practiceQuestionCount'])+" original practice questions")
            expect(page.locator(".ssc-hero-description")).to_contain_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",manifest['mockQuestionCount'])+" additional mock questions")
            expect(page.locator(".ssc-hero-description")).to_contain_text("Full mock tests are available.")
            # The SSC mock card must sit below the title with a normal-width text column.
            geometry=page.evaluate("""()=>{const hero=document.querySelector('.ssc-hero'),heading=hero.querySelector('h1'),mock=hero.querySelector('.hero-mock-series'),copy=mock.querySelector('.ssc-mock-copy'),arrow=mock.querySelector('.ssc-mock-arrow'),side=hero.querySelector('.studio-hero-side'),r=e=>{const b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,right:b.right,bottom:b.bottom}};return {heading:r(heading),hero:r(hero),mock:r(mock),copy:r(copy),arrow:r(arrow),side:r(side),children:mock.children.length,columns:getComputedStyle(mock).gridTemplateColumns}}""")
            assert geometry["children"]==2,"Duplicate mock icon displaced SSC hero text"
            assert geometry["mock"]["y"]>=geometry["heading"]["bottom"],"SSC mock card overlaps preparation heading"
            assert 44<=geometry["mock"]["h"]<=100,"SSC mock card height indicates broken grid"
            assert geometry["copy"]["x"]-geometry["mock"]["x"]<=55 and geometry["copy"]["w"]>=geometry["mock"]["w"]-80,"SSC mock text is squeezed or right-aligned"
            assert geometry["copy"]["right"]<=geometry["arrow"]["x"]+1 and geometry["arrow"]["right"]<=geometry["mock"]["right"]+1,"SSC mock card content overlaps"
            assert abs(geometry["mock"]["w"]-geometry["side"]["w"])<=2,"SSC mock series must be full width"
            expect(page.locator(".ssc-track-pills .ssc-track-pill")).to_have_count(9)
            expect(page.locator("#daily-study .streak-week .streak-day")).to_have_count(7)
            workspace=page.locator("details.ssc-panel").filter(has=page.locator("summary").get_by_text("Your workspace",exact=True))
            expect(workspace).to_have_count(1)
            assert workspace.get_attribute("open") is None
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),"SSC home overflow"
            today=page.evaluate("localDay()")
            nursing_streak=page.evaluate("d=>localStorage.getItem('nursing-study-streak-day-v1:'+d)",today)
            expect(page.get_by_role("button",name="I studied today")).to_be_visible()
            page.get_by_role("button",name="I studied today").click()
            expect(page.get_by_role("button",name="Today counted ✓")).to_be_visible()
            assert page.evaluate("d=>localStorage.getItem('sarkaripe-exam:ssc:study-day-v1:manual:'+d)",today)=="1"
            assert page.evaluate("d=>localStorage.getItem('nursing-study-streak-day-v1:'+d)",today)==nursing_streak
            page.get_by_role("navigation",name="Main navigation").get_by_role("link",name="Metrics",exact=True).click()
            expect(page.locator("#metrics .study-streak-annual")).to_be_visible()
            assert page.locator("#metrics .streak-year-day").count() in (365,366)
            assert page.locator("#metrics .streak-year-day[data-status=done]").count()==1
            # Three distinct actual study days: Nursing-only (two days ago),
            # SSC-only (yesterday), overlapping Nursing answers + SSC today.
            union=page.evaluate("""()=>{const today=localDay(),nursing=offsetDay(today,-2),ssc=offsetDay(today,-1);
             localStorage.setItem('nursing-study-streak-day-v1:'+nursing,'1');
             localStorage.setItem('sarkaripe-exam:ssc:study-day-v1:'+ssc,'1');
             const keys=['nursing-study-streak-day-v1:'+nursing,'nursing-study-streak-day-v1:'+today,'sarkaripe-exam:ssc:study-day-v1:'+ssc,'sarkaripe-exam:ssc:study-day-v1:manual:'+today];
             return {today,nursing,ssc,keys,values:keys.map(k=>localStorage.getItem(k))}}""")
            page.reload(wait_until="domcontentloaded")
            expect(page.locator("#metrics .study-streak-annual .streak-stat strong").first).to_have_text("2 days")
            expect(page.locator("#metrics .study-streak-annual .streak-stat strong").nth(1)).to_have_text("2 days")
            if union["nursing"][:4]==union["today"][:4]:
                expect(page.locator("#metrics .streak-year-day[data-day='"+union["nursing"]+"']")).to_have_attribute("data-status","empty")
            if union["ssc"][:4]==union["today"][:4]:
                expect(page.locator("#metrics .streak-year-day[data-day='"+union["ssc"]+"']")).to_have_attribute("data-status","done")
            expect(page.locator(".exam-family-count[data-family=nursing]")).to_have_count(0)
            page.get_by_role("navigation",name="Main navigation").get_by_role("link",name="Library",exact=True).click()
            expect(page.locator("#library .library-deck-title")).to_have_text("SSC chapter library")
            expect(page.locator("#library.exam-library-view .exam-library-heading")).to_have_count(1)
            expect(page.locator("#library .exam-library-deck .exam-library-grid")).to_have_count(expected_study_areas)
            expect(page.locator("#library .exam-library-grid .chapter-card.exam-family-card")).to_have_count(0)
            expect(page.locator("#library #library-overview .stat")).to_have_count(5)
            expect(page.locator("#library .study-area-panel")).to_have_count(expected_study_areas)
            cards=page.locator("#library .ssc-library-grid .chapter")
            expect(cards).to_have_count(len(expected_chapter_ids))
            actual_chapter_ids=cards.evaluate_all("els=>els.map(e=>window.SarkariPeExams.routeParams(new URL(e.href)).get('chapter'))")
            assert len(actual_chapter_ids)==len(set(actual_chapter_ids)) and set(actual_chapter_ids)==expected_chapter_ids, "Library must expose each published practice chapter exactly once"
            assert cards.evaluate_all("""els=>els.every(e=>{const u=new URL(e.href);return u.origin===location.origin&&!u.search&&!u.hash&&/^\\/ssc\\/chapters\\/[a-z0-9-]+\\/$/.test(u.pathname)&&window.SarkariPeExams.routeParams(u).get('exam')==='ssc'})""")
            assert page.locator("#library .study-area-panel").evaluate_all("els=>els.every(e=>e.open)")
            assert page.locator("#library .study-area-panel>summary").evaluate_all("els=>els.every(e=>getComputedStyle(e,'::after').content!=='none')"), "Study groups need the shared disclosure indicator"
            first_group=page.locator("#library .study-area-panel").first
            first_group.locator("summary").click()
            assert not first_group.evaluate("e=>e.open")
            first_group.locator("summary").click()
            assert first_group.evaluate("e=>e.open")
            assert page.locator("#library .study-area-panel>summary").evaluate_all("els=>els.every(e=>e.getBoundingClientRect().right-e.querySelector(\".group-count\").getBoundingClientRect().right<=55)"), "Study-area counts should align to the right"
            assert page.evaluate("""()=>{const h=document.querySelector('.ssc-library-heading'),copy=h.firstElementChild,b=h.getBoundingClientRect(),c=copy.getBoundingClientRect();return c.left-b.left>=6}"""), "SSC chapter heading needs a readable gutter"
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"), "SSC chapter library overflow"
            assert page.locator("#library .ssc-library-grid").evaluate_all("els=>els.every(e=>{const n=getComputedStyle(e).gridTemplateColumns.split(' ').length;return n===(innerWidth<=700?1:2)})"), "SSC chapter grid does not match Nursing breakpoints"
            expect(page.get_by_role("link",name="Arithmetic",exact=False).first).to_be_visible()
            page.get_by_role("link",name="Arithmetic",exact=False).first.click()
            expect(page.locator("#ssc-question-reader")).to_be_visible()
            expect(page.locator("#ssc-question-reader")).to_contain_text("Question 1 / 40")
            page.locator("#ssc-question-reader input[type=radio]").nth(2).check()
            page.get_by_role("button",name="Check answer",exact=True).click()
            expect(page.locator("#ssc-question-reader .quiz-feedback")).to_contain_text("Correct")
            assert page.evaluate("()=>JSON.parse(localStorage.getItem('sarkaripe-exam:ssc:practice:v1')).some(r=>r.id==='ssc:arith-p01-001'&&r.correct)")
            assert page.evaluate("localStorage.getItem('nursing-routine-v1')")==fixture["routine"]
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),"SSC workspace overflow"
            page.goto(base,wait_until="domcontentloaded")
            expect(page.locator("html")).to_have_attribute("data-exam","ssc")
            assert page.evaluate("localStorage.getItem('nursing-marks-v1')")==fixture["saved"]
            assert page.evaluate("localStorage.getItem('nursing-recent-v1')")==fixture["recent"]
            assert page.evaluate("localStorage.getItem('nursing-completion-v1')")=="{}"
            assert page.evaluate("localStorage.getItem('nursing-routine-v1')")==fixture["routine"]
            page.goto(base+"?"+urlencode({"doc":sample}),wait_until="domcontentloaded")
            expect(page.locator("html")).to_have_attribute("data-exam","nursing")
            try:
                ready(page)
            except Exception:
                print("Legacy reader diagnostics:", route_diagnostics[-30:], flush=True)
                print("Reader dependencies:", page.evaluate("()=>({marked:typeof window.marked,DOMPurify:typeof window.DOMPurify})"), flush=True)
                raise
            assert page.evaluate("localStorage.getItem('sarkaripe-exam-v1')")=="ssc","legacy resource must not overwrite explicit preference"
            page.get_by_role("combobox",name="Switch exam").select_option("all")
            expect(page.locator("html")).to_have_attribute("data-exam","all")
            expect(page.locator("#home .study-streak .streak-stat strong").first).to_have_text("3 days")
            expect(page.locator("#home .study-streak .streak-stat strong").nth(1)).to_have_text("3 days")
            expect(page.locator("#home .streak-day[data-status=done]")).to_have_count(3)
            expect(page.locator("#home .exam-daily-total strong")).to_have_text("2")
            page.get_by_role("navigation",name="Main navigation").get_by_role("link",name="My Progress").click()
            expect(page.get_by_role("heading",name="Progress by exam")).to_be_visible(timeout=30000)
            expect(page.get_by_role("link",name="Open Nursing progress ›")).to_be_visible()
            page.get_by_role("navigation",name="Main navigation").get_by_role("link",name="Metrics",exact=True).click()
            expect(page.locator("#metrics .study-streak-annual")).to_be_visible()
            assert page.locator("#metrics .streak-year-day").count() in (365,366)
            expect(page.locator("#metrics-personal")).to_be_visible()
            expect(page.get_by_text("Monthly history",exact=True)).to_be_visible()
            expect(page.locator("#metrics .study-streak-annual .streak-stat strong").first).to_have_text("3 days")
            expect(page.locator("#metrics .study-streak-annual .streak-stat strong").nth(1)).to_have_text("3 days")
            expected_current_year=sum(d[:4]==union["today"][:4] for d in (union["today"],union["nursing"],union["ssc"]))
            expect(page.locator("#metrics .streak-year-day[data-status=done]")).to_have_count(expected_current_year)
            for day in (union["today"],union["nursing"],union["ssc"]):
                if day[:4]==union["today"][:4]:
                    expect(page.locator("#metrics .streak-year-day[data-day='"+day+"']")).to_have_attribute("data-status","done")
            expect(page.locator("#metrics-personal .history-year-summary .history-month-detail")).to_contain_text("3 active days")
            expect(page.locator("#metrics-personal .history-year-solved")).to_have_text("2 MCQs solved")
            page.get_by_text("Monthly history",exact=True).click()
            for month in set(d[:7] for d in (union["today"],union["nursing"],union["ssc"])):
                distinct=sum(d[:7]==month for d in (union["today"],union["nursing"],union["ssc"]))
                expect(page.locator("#study-month-history .history-month[data-month='"+month+"'] .history-month-detail")).to_contain_text(str(distinct)+(" active day" if distinct==1 else " active days"))
            assert page.evaluate("ks=>ks.map(k=>localStorage.getItem(k))",union["keys"])==union["values"],"All activity must be read-only"
            assert page.evaluate("localStorage.getItem('nursing-routine-v1')")==fixture["routine"]
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),"All Metrics overflow"
            page.get_by_role("navigation",name="Main navigation").get_by_role("link",name="Saved",exact=True).click()
            expect(page.get_by_text("Existing saved question fixture",exact=True)).to_be_visible()
            expect(page.get_by_role("link",name="Practise saved question ›")).to_have_attribute("href",__import__("re").compile(r"session=saved"))
            page.get_by_role("navigation",name="Main navigation").get_by_role("link",name="Resume",exact=True).click()
            expect(page.locator("#resume-page .recent-card")).to_be_visible()
            page.get_by_role("combobox",name="Switch exam").select_option("nursing")
            expect(page.locator("#home")).to_be_visible(timeout=30000)
            expect(page.locator("html")).to_have_attribute("data-exam","nursing")
            expect(page.get_by_role("navigation",name="Main navigation").get_by_role("link",name="Library",exact=True)).to_be_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),"Nursing header overflow"
            page.goto(base+"master-series.html",wait_until="domcontentloaded")
            expect(page.get_by_role("combobox",name="Switch exam")).to_be_visible()
            expect(page.locator("html")).to_have_attribute("data-exam","nursing")
            print(f"Exam selection {width}x{height}: neutral first visit, exact count, isolated SSC, saved state, legacy URL ownership and Nursing switch passed.",flush=True)


def verify_ssc_full_mock_fixture(browser):
    """Exercise an isolated 100-item SSC simulation without publishing fixture questions."""
    from datetime import datetime, timezone
    catalog_path=site/"ssc-catalog.json"
    live_bytes=catalog_path.read_bytes()
    live=json.loads(live_bytes)
    live_manifest=json.loads((site/'ssc-data/v2/manifest.json').read_bytes())
    assert live["questionCount"]==len(live["questions"])==live_manifest["questionCount"]
    assert live["practiceQuestionCount"]==live_manifest["practiceQuestionCount"] and live["mockQuestionCount"]==live_manifest["mockQuestionCount"]
    assert len(live["mocks"])==len(live_manifest["mocks"]) and len(live["mocks"])>=4
    assert live["questionCount"]==live["practiceQuestionCount"]+live["mockQuestionCount"]
    assert live["mocks"][0]["id"]=="cgl-2026-tier1-mock-01"
    payload=json.loads(live_bytes)
    # Retain only a copy of the original P01 practice objects in this isolated fixture.
    # Do not copy later practice or published mock records into the synthetic mock inventory.
    payload["questions"]=[q for q in payload["questions"] if q.get("purpose","practice")=="practice" and q["id"].startswith("ssc:arith-p01-")]
    assert [q["id"] for q in payload["questions"]]==[f"ssc:arith-p01-{i:03d}" for i in range(1,21)]
    practice_topics={(q["chapterId"],q["topicId"]) for q in payload["questions"]}
    practice_chapters={c for c,t in practice_topics}
    payload["chapters"]=[dict(c,topics=[t for t in c["topics"] if (c["id"],t["id"]) in practice_topics]) for c in payload["chapters"] if c["id"] in practice_chapters]
    payload["mocks"]=[]
    assert len(payload["questions"])==20 and len(payload["chapters"])==1
    profile_id="cgl-2026-tier1"
    mock_id="cgl-2026-tier1-mock-01"
    subjects=("reasoning","general-awareness","quant","english")
    fixture_questions=[]
    for section,subject in enumerate(subjects):
        chapter="qa-ssc-"+subject
        payload["chapters"].append({"id":chapter,"name":"TEST ONLY "+subject,"subject":subject,"topics":[{"id":"fixture","name":"TEST ONLY"}]})
        for pos in range(25):
            number=section*25+pos+1
            # These numbered prompts exercise the engine, not the editorial bank.
            # All IDs, stems, objectives and option strings are distinct.
            options=[f"TEST ONLY {number} option {letter}" for letter in "ABCD"]
            answer=(number-1)%4
            rationales=[f"TEST ONLY {number}: option {letter} is "+("the fixture key." if i==answer else "not the fixture key.") for i,letter in enumerate("ABCD")]
            rationale="\n\n".join(f"{letter}. "+("Correct. " if i==answer else "Incorrect. ")+rationales[i] for i,letter in enumerate("ABCD"))
            fixture_questions.append({"id":f"ssc:qa-full-mock-{number:03d}","chapterId":chapter,"topicId":"fixture","objective":f"TEST ONLY navigation objective {number}","difficulty":"easy" if pos<10 else "medium" if pos<20 else "difficult","text":f"TEST ONLY question {number}: choose the designated fixture option.","options":options,"answer":answer,"rationale":rationale,"optionRationales":rationales,"reviewed":True,"source":{"kind":"original","reference":"Synthetic in-memory browser test fixture only. Not learner content or a published exam."},"examProfiles":[profile_id],"purpose":"mock","mockId":mock_id})
    payload["questions"].extend(fixture_questions)
    payload["questionCount"]=120
    payload["practiceQuestionCount"]=20
    payload["mockQuestionCount"]=100
    payload["mocks"]=[{"id":mock_id,"title":"TEST ONLY SSC CGL Tier I Mock","profileId":profile_id,"version":1,"questionIds":[q["id"] for q in fixture_questions],"seriesId":profile_id,"seriesTitle":"TEST ONLY SSC CGL","stage":"Tier I","questions":100,"minutes":60,"correctMarks":2,"penalty":.5,"seriesHref":"./exams.html?"+urlencode({"exam":"ssc","mocks":"1","series":profile_id})}]
    # Match the production v2 format using the in-memory synthetic payload only.
    import hashlib
    public_files={}
    def compact(value): return (json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8')
    def pack(rows):
        body=compact(rows); digest=hashlib.sha256(body).hexdigest(); name=digest+'.json'; public_files[name]=body
        return {'path':'./ssc-data/v2/'+name,'sha256':digest,'byteCount':len(body),'count':len(rows)}
    fixture_chapters=[]
    for ch in payload['chapters']:
        rows=[q for q in payload['questions'] if q.get('purpose','practice')=='practice' and q['chapterId']==ch['id']]
        fixture_chapters.append(dict(ch,practiceCount=len(rows),practiceIds=[q['id'] for q in rows],practiceShards=[pack(rows)] if rows else [],topics=[dict(t,practiceCount=sum(q['topicId']==t['id'] for q in rows)) for t in ch['topics']]))
    fixture_mock=dict(payload['mocks'][0],sections=[dict(pack(fixture_questions[i*25:(i+1)*25]),subject=subject) for i,subject in enumerate(subjects)])
    public_files['manifest.json']=compact({'schema':2,'exam':'ssc','catalogSha256':hashlib.sha256(compact(payload)).hexdigest(),'questionCount':120,'practiceQuestionCount':20,'mockQuestionCount':100,'chapters':fixture_chapters,'mocks':[fixture_mock]})
    catalog_url=base+'ssc-data/v2/*'
    def fixture_route(route):
        name=route.request.url.rsplit('/',1)[-1]
        if name not in public_files: return route.fulfill(status=404,body='Not found')
        return route.fulfill(content_type='application/json',body=public_files[name])
    discovery=base+"exams.html?"+urlencode({"exam":"ssc","mocks":"1"})
    series_url=base+"exams.html?"+urlencode({"exam":"ssc","mocks":"1","series":profile_id})
    attempt_key="sarkaripe-exam:ssc:attempts:v1"
    practice_key="sarkaripe-exam:ssc:practice:v1"
    def attempts(page):
        return page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
    def only_attempt(page,mode):
        records=[a for a in attempts(page) if a.get("mode")==mode]
        assert len(records)==1,f"Expected one {mode} attempt"
        return records[0]
    def nursing_bytes(page):
        return page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")
    def activity(page):
        return page.evaluate("(data)=>SarkariPeSSCData.activitySummary(localStorage,data)",payload)["daily"]
    def open_preflight(page,mode,decline=False):
        page.get_by_role("button",name="Open Mock Test",exact=True).click()
        dialog=page.locator("dialog.exam-instructions[open]")
        expect(dialog.get_by_role("heading",name="General instructions",exact=True)).to_be_visible()
        before=attempts(page)
        expect(page.locator(".ssc-mock-exam:visible,#ssc-mock-timer:visible")).to_have_count(0)
        dialog.get_by_role("button",name="Next",exact=True).click()
        modal_mode=dialog.locator('input[name="exam-instructions-mode"][value="'+mode+'"]')
        if not modal_mode.is_checked():
            modal_mode.check()
        expect(modal_mode).to_be_checked()
        for label,value in [("Questions","100"),("Time limit","60 min"),("Maximum marks","200"),("Correct answer","+2"),("Incorrect answer","−0.5")]:
            fact=dialog.locator(".exam-instructions-facts > div").filter(has=page.get_by_text(label,exact=True))
            expect(fact.locator("dd")).to_have_text(value)
        ready_button=dialog.get_by_role("button",name="I am ready to begin",exact=True)
        expect(ready_button).to_be_disabled()
        assert attempts(page)==before
        no_overflow(page)
        if decline:
            dialog.get_by_role("button",name="Cancel",exact=True).click()
            expect(dialog).to_have_count(0)
            assert attempts(page)==before
            expect(page.locator(".ssc-mock-exam:visible,#ssc-mock-timer:visible")).to_have_count(0)
            return
        dialog.get_by_role("checkbox",name="I have read and understood the instructions.").check()
        expect(ready_button).to_be_enabled()
        assert attempts(page)==before
        ready_at=page.evaluate("Date.now()")
        ready_button.click()
        expect(dialog).to_have_count(0)
        active=page.locator(".ssc-mock-exam")
        expect(active).to_be_visible(timeout=30000)
        expect(active).to_have_attribute("data-ssc-mode",mode)
        assert only_attempt(page,mode)["startedAt"]>=ready_at,"Attempt clock started before Ready"
        expect(active.locator(".exam-guest-avatar svg")).to_be_visible()
        expect(active).to_have_class(re.compile("exam-simulator-shell"))
        expect(active.locator(".exam-simulator-question")).to_be_visible()
        expect(active.locator(".exam-simulator-palette")).to_be_visible()
        expect(active.locator(".exam-camera-note")).to_contain_text("Practice only")
        assert active.locator(".exam-focus-toggle").evaluate("e=>getComputedStyle(e).backgroundColor===(document.documentElement.dataset.theme===\'dark\'?\'rgb(196, 181, 253)\':\'rgb(109, 40, 217)\')")
        camera=active.locator(".exam-camera-toggle")
        if camera.count():
            expect(camera).to_have_text("Enable Camera Preview")
            page.evaluate("""()=>Object.defineProperty(navigator.mediaDevices,'getUserMedia',{configurable:true,value:()=>Promise.reject(new DOMException('denied','NotAllowedError'))})""")
            camera.click()
            expect(active.locator(".exam-camera-status")).to_contain_text("permission denied")
            expect(active.locator(".exam-guest-avatar svg")).to_be_visible()
        if page.viewport_size["width"]<=600:
            palette_toggle=active.locator(".exam-simulator-palette-disclosure > summary")
            palette_toggle.click()
            expect(active.locator(".ssc-mock-palette")).to_be_hidden()
            palette_toggle.click()
            expect(active.locator(".ssc-mock-palette")).to_be_visible()
        expect(page.locator("body")).to_have_attribute("data-mock-focus","true")
        expect(page.locator("body > .topbar")).to_be_hidden()
        expect(page.locator("body > footer")).to_be_hidden()
        assert active.evaluate("""e=>{const q=e.querySelector('.ssc-mock-question-pane').getBoundingClientRect(),p=e.querySelector('.ssc-mock-palette-pane').getBoundingClientRect();return innerWidth>=850?q.right<=p.left+2:p.top>=q.bottom-2}""")
        active.get_by_role("button",name="Exit Focus",exact=True).click()
        expect(page.locator("body")).to_have_attribute("data-mock-focus","false")
        expect(page.locator("body > .topbar")).to_be_visible()
        active.get_by_role("button",name="Enter Focus",exact=True).click()
        expect(page.locator("body > .topbar")).to_be_hidden()
        page.keyboard.press("Escape")
        expect(page.locator("body > .topbar")).to_be_visible()
        expect(active).to_be_visible()
        active.get_by_role("button",name="Enter Focus",exact=True).click()
        expect(page.locator("body > .topbar")).to_be_hidden()
        no_overflow(page)
    def question(page,index):
        active=page.locator(".ssc-mock-exam")
        expect(active).to_have_attribute("data-ssc-question-index",str(index),timeout=10000)
        expect(active.locator(".ssc-mock-stem")).to_have_text(fixture_questions[index]["text"])
        expect(active.locator("input[name=ssc-mock-choice]")).to_have_count(4)
        # A distinctive full rationale must not appear in the live question UI.
        expect(active).not_to_contain_text(f"TEST ONLY {index+1}: option ")
        no_overflow(page)
    def locked(page,index):
        locator=page.locator(f'.ssc-mock-exam [data-question-index="{index}"]')
        if locator.count():
            expect(locator).to_be_disabled()
    def tick_to(page,timestamp):
        delay=max(0,int(timestamp-page.evaluate("Date.now()"))+1100)
        page.clock.fast_forward(delay)
    for width,height in [(1440,900),(390,844)]:
        with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce",service_workers="block",timezone_id="Asia/Kolkata") as context:
            page=context.new_page()
            # Exact same-origin catalog interception. Never serve or write the
            # synthetic material to a real website, file, or persistent profile.
            page.route(catalog_url,fixture_route)
            page.clock.install(time=datetime(2026,12,29,12,0,tzinfo=timezone.utc))
            page.goto(discovery,wait_until="domcontentloaded")
            series=page.locator('.ts-card[data-series-id="'+profile_id+'"]')
            expect(series).to_be_visible(timeout=30000)
            expect(series).to_contain_text("TEST ONLY SSC CGL")
            expect(series).to_contain_text("60 min")
            expect(series).to_contain_text("+2 correct")
            expect(series).to_contain_text("−0.5 wrong")
            expect(page.locator(".ts-result")).to_have_text("1 available series")
            page.evaluate("""()=>{localStorage.setItem('nursing-routine-v1','{"days":{},"banks":{},"outcomes":{}}');localStorage.setItem('nursing-marks-v1','[]');localStorage.setItem('nursing-recent-v1','[]')}""")
            nursing=nursing_bytes(page)
            series.get_by_role("link",name="Open Series ›",exact=True).click()
            expect(page.locator('[data-ssc-series="'+profile_id+'"]')).to_be_visible(timeout=30000)
            series_test=page.locator('[data-ssc-mock="'+mock_id+'"]')
            expect(series_test).to_be_visible()
            expect(series_test).to_have_class(re.compile("exam-series-card"))
            expect(series_test.locator(".exam-series-card-title")).to_be_visible()
            expect(series_test.locator(".exam-series-card-actions")).to_be_visible()
            expect(series_test.locator("xpath=..")).to_have_class(re.compile("exam-series-grid"))
            series_test.get_by_text("Open Mock Test",exact=True).click()
            reader=page.locator("#ssc-mock-reader")
            expect(reader).to_be_visible(timeout=30000)
            open_preflight(page,"strict",decline=True)
            assert attempts(page)==[]
            open_preflight(page,"strict")
            question(page,0)
            # Simulate a bfcache return. The outer workspace must mount a new
            # reader from the same attempt without a second active clock/listener.
            attempt_id=only_attempt(page,"strict")["id"]
            page.evaluate("""()=>{window.__oldSSCMockReader=document.querySelector('#ssc-mock-reader');window.dispatchEvent(new PageTransitionEvent('pagehide',{persisted:true}));window.dispatchEvent(new PageTransitionEvent('pageshow',{persisted:true}))}""")
            expect(page.locator(".ssc-mock-exam")).to_be_visible(timeout=30000)
            assert page.evaluate("!window.__oldSSCMockReader.isConnected")
            assert only_attempt(page,"strict")["id"]==attempt_id
            expect(page.locator("body")).to_have_attribute("data-mock-focus","true")
            expect(page.locator(".exam-focus-toggle")).to_have_count(1)
            question(page,0)
            locked(page,25)
            expect(page.locator("#ssc-mock-timer")).to_be_visible()
            expect(page.locator("#ssc-mock-section-timer")).to_be_visible()
            expect(page.get_by_role("button",name="Pause Timer",exact=True)).to_have_count(0)
            page.locator("input[name=ssc-mock-choice]").nth(0).check()
            page.get_by_role("button",name="Mark for Review",exact=True).click()
            expect(page.get_by_role("button",name="Remove Review Mark",exact=True)).to_be_visible()
            page.get_by_role("button",name="Next Question",exact=True).click()
            question(page,1)
            page.locator("input[name=ssc-mock-choice]").nth(2).check()
            strict=only_attempt(page,"strict")
            assert strict["answers"]=={fixture_questions[0]["id"]:0,fixture_questions[1]["id"]:2}
            assert fixture_questions[0]["id"] in strict["marked"]
            assert activity(page)["solved"]==2 and activity(page)["graded"]==0 and activity(page)["unknown"]==2
            assert page.evaluate("k=>localStorage.getItem(k)",practice_key) is None
            # Each strict section opens only after its complete 15-minute window.
            started=strict["startedAt"]
            tick_to(page,started+15*60*1000-10000)
            question(page,1)
            locked(page,25)
            for section in range(1,4):
                tick_to(page,started+section*15*60*1000)
                question(page,section*25)
                locked(page,section*25-1)
                if section<3:
                    locked(page,(section+1)*25)
            tick_to(page,started+60*60*1000)
            acknowledge_mock_completion(page,"#ssc-mock-result")
            expect(page.locator("#ssc-mock-result")).to_be_visible(timeout=10000)
            expect(page.locator("body > .topbar")).to_be_visible()
            expect(page.locator("body > footer")).to_be_visible()
            strict=only_attempt(page,"strict")
            assert strict["completedAt"] is not None
            assert {key:strict["result"][key] for key in ("right","wrong","blank","score")}=={"right":1,"wrong":1,"blank":98,"score":1.5}
            assert strict["result"]["elapsedMs"]==60*60*1000
            assert activity(page)["solved"]==2 and activity(page)["graded"]==2 and activity(page)["unknown"]==0
            result=page.locator("#ssc-mock-result")
            for key,value in [("right","1"),("wrong","1"),("blank","98"),("score","1.5")]:
                expect(result).to_have_attribute("data-"+key,value)
            review=page.locator(".ssc-mock-review")
            expect(review).to_be_visible()
            cards=review.locator(".ssc-mock-review-card")
            expect(cards).to_have_count(5)
            expect(cards.first).to_contain_text(fixture_questions[0]["text"])
            expect(cards.first).to_contain_text("Your answer · Correct")
            expect(cards.nth(1)).to_contain_text("Correct answer")
            expect(cards.nth(1)).to_contain_text("Your answer")
            explanation=cards.first.locator("details.ssc-mock-explanation")
            assert explanation.get_attribute("open") is None
            explanation.locator("summary").click()
            expect(explanation).to_contain_text(fixture_questions[0]["rationale"])
            expect(review).not_to_contain_text(fixture_questions[5]["text"])
            page.get_by_role("button",name="Next review page",exact=True).click()
            expect(review).to_contain_text(fixture_questions[5]["text"])
            no_overflow(page)
            # A new flexible attempt has separate mode/clock and can cross sections.
            page.goto(series_url,wait_until="domcontentloaded")
            expect(page.locator("[data-ssc-attempt]")).to_have_count(1,timeout=30000)
            page.locator('[data-ssc-mock="'+mock_id+'"]').get_by_text("Open Mock Test",exact=True).click()
            expect(reader).to_be_visible(timeout=30000)
            open_preflight(page,"flexible")
            question(page,0)
            expect(page.locator("#ssc-mock-timer")).to_be_visible()
            expect(page.locator("#ssc-mock-section-timer:visible")).to_have_count(0)
            page.locator("input[name=ssc-mock-choice]").nth(0).check()
            page.locator('.ssc-mock-exam [data-question-index="99"]').click()
            question(page,99)
            page.locator("input[name=ssc-mock-choice]").nth(0).check()
            page.get_by_role("button",name="Clear Answer",exact=True).click()
            assert fixture_questions[99]["id"] not in only_attempt(page,"flexible")["answers"]
            page.locator("input[name=ssc-mock-choice]").nth(0).check()
            page.get_by_role("button",name="Mark for Review",exact=True).click()
            page.locator('.ssc-mock-exam [data-question-index="25"]').click()
            question(page,25)
            page.locator('.ssc-mock-exam [data-question-index="99"]').click()
            question(page,99)
            before_leave=only_attempt(page,"flexible")
            page.get_by_role("button",name="Save and Leave",exact=True).click()
            saved_entry=page.locator('[data-ssc-attempt="'+before_leave["id"]+'"]')
            expect(saved_entry).to_be_visible(timeout=30000)
            saved_entry.get_by_text("Resume saved test",exact=True).click()
            question(page,99)
            after_leave=only_attempt(page,"flexible")
            assert after_leave["id"]==before_leave["id"] and after_leave["startedAt"]==before_leave["startedAt"]
            assert after_leave["answers"]==before_leave["answers"] and after_leave["marked"]==before_leave["marked"]
            assert after_leave["elapsedMs"]>=before_leave["elapsedMs"]
            page.get_by_role("button",name="Pause Timer",exact=True).click()
            paused=only_attempt(page,"flexible")
            assert paused["pausedAt"] is not None and paused["answers"]=={fixture_questions[0]["id"]:0,fixture_questions[99]["id"]:0}
            pause_choices=page.locator("input[name=ssc-mock-choice]")
            expect(pause_choices).to_have_count(4)
            for radio in pause_choices.all():
                expect(radio).to_be_disabled()
            expect(page.locator('.ssc-mock-exam [data-question-index="25"]')).to_be_disabled()
            frozen=paused["elapsedMs"]
            frozen_clock=page.locator("#ssc-mock-timer").inner_text()
            page.clock.fast_forward(5*60*1000)
            expect(page.locator("#ssc-mock-timer")).to_have_text(frozen_clock)
            page.reload(wait_until="domcontentloaded")
            expect(reader).to_be_visible(timeout=30000)
            resume_entry=reader.get_by_text("Resume Saved Test",exact=True)
            if resume_entry.count():
                resume_entry.click()
            resume_timer=page.get_by_role("button",name="Resume Timer",exact=True)
            expect(resume_timer).to_be_visible()
            assert only_attempt(page,"flexible")["elapsedMs"]==frozen
            expect(page.locator("#ssc-mock-timer")).to_have_text(frozen_clock)
            resume_timer.click()
            question(page,99)
            expect(page.locator("input[name=ssc-mock-choice]").nth(0)).to_be_checked()
            expect(page.get_by_role("button",name="Remove Review Mark",exact=True)).to_be_visible()
            resumed=only_attempt(page,"flexible")
            assert resumed["id"]==paused["id"] and resumed["startedAt"]==paused["startedAt"] and resumed["pausedAt"] is None
            assert resumed["elapsedMs"]-frozen<3000,"Paused time unexpectedly counted after resume"
            submit_full_mock(page,cancel_first=True,acknowledge=False)
            expect(page.locator("dialog.exam-action-dialog[open]")).to_be_visible()
            completed_before_back=only_attempt(page,"flexible")
            assert completed_before_back["completedAt"] is not None
            page.goto(series_url,wait_until="domcontentloaded")
            expect(page.locator("[data-ssc-attempt]")).to_have_count(2,timeout=30000)
            page.go_back(wait_until="domcontentloaded")
            expect(page.locator("#ssc-mock-result")).to_be_visible(timeout=30000)
            expect(page.locator("dialog.exam-action-dialog[open]")).to_have_count(0)
            assert only_attempt(page,"flexible")==completed_before_back
            page.go_forward(wait_until="domcontentloaded")
            expect(page.locator("[data-ssc-attempt]")).to_have_count(2,timeout=30000)
            page.go_back(wait_until="domcontentloaded")
            expect(page.locator("#ssc-mock-result")).to_be_visible(timeout=30000)
            expect(page.locator("dialog.exam-action-dialog[open]")).to_have_count(0)
            flexible=only_attempt(page,"flexible")
            assert flexible==completed_before_back
            assert {key:flexible["result"][key] for key in ("right","wrong","blank","score")}=={"right":1,"wrong":1,"blank":98,"score":1.5}
            assert only_attempt(page,"strict")==strict,"Flexible test mutated strict history"
            assert activity(page)["solved"]==3 and activity(page)["graded"]==3,"Reattempt must not double-count the same question/day"
            assert page.evaluate("k=>localStorage.getItem(k)",practice_key) is None
            page.goto(series_url,wait_until="domcontentloaded")
            expect(page.locator("[data-ssc-attempt]")).to_have_count(2,timeout=30000)
            page.locator('[data-ssc-attempt="'+flexible["id"]+'"]').get_by_text("View result",exact=True).click()
            expect(page.locator("#ssc-mock-result")).to_be_visible(timeout=10000)
            assert only_attempt(page,"flexible")==flexible,"Opening history changed submitted result"
            page.goto(base+"exams.html?exam=ssc",wait_until="domcontentloaded")
            expect(page.locator(".ssc-hero-description")).to_contain_text("20 original practice questions",timeout=30000)
            expect(page.locator("#daily-study .daily-total strong")).to_have_text("3 MCQs")
            expect(page.locator(".hero-mock-series")).to_contain_text("1 published test")
            # Mock-only chapters and records must never appear in the real practice bank.
            page.goto(base+"exams.html?exam=ssc&library=1",wait_until="domcontentloaded")
            expect(page.get_by_role("link",name="Arithmetic",exact=False).first).to_be_visible(timeout=30000)
            expect(page.get_by_text("TEST ONLY",exact=False)).to_have_count(0)
            page.goto(base+"exams.html?"+urlencode({"exam":"ssc","library":"1","chapter":"quant-arithmetic"}),wait_until="domcontentloaded")
            expect(page.locator("#ssc-question-reader")).to_contain_text("Question 1 / 20",timeout=30000)
            expect(page.locator("#ssc-question-reader")).not_to_contain_text("TEST ONLY")
            assert page.evaluate("k=>localStorage.getItem(k)",practice_key) is None
            assert nursing_bytes(page)==nursing,"SSC mocks changed Nursing storage"
            no_overflow(page)
            page.unroute(catalog_url)
            actual=page.evaluate("async()=>await(await fetch('./ssc-catalog.json',{cache:'no-store'})).json()")
            assert actual==live,"Synthetic fixture escaped its isolated catalog route"
            assert catalog_path.read_bytes()==live_bytes,"Browser test rewrote live catalog"
            print(f"SSC synthetic 100-question mock {width}x{height}: discovery/instructions, strict sections/expiry, flexible pause/resume, score/history, unique activity and practice isolation passed.",flush=True)

def verify_ssc_v2_network_and_offline(browser):
    """Only metadata on overview, verified body shards before starts, snapshot-only resume."""
    manifest=json.loads((site/'ssc-data/v2/manifest.json').read_bytes())
    data=json.loads((site/'ssc-catalog.json').read_bytes())
    mock=manifest['mocks'][0]
    chapter=next(c for c in manifest['chapters'] if c['id']=='quant-arithmetic')
    manifest_path='ssc-data/v2/manifest.json'
    shard_prefix='ssc-data/v2/'
    attempt_key='sarkaripe-exam:ssc:attempts:v1'
    def requested(urls):
        return [url.split('?',1)[0].rsplit('/',1)[-1] for url in urls if shard_prefix in url]
    def unchanged(page,before):
        assert page.evaluate("k=>localStorage.getItem(k)",attempt_key)==before
    for width,height in [(1440,900),(390,844)]:
        with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce",service_workers="block") as context:
            page=context.new_page(); urls=[]
            page.on('request',lambda req:urls.append(req.url))
            for query in ['exam=all','exam=ssc','exam=ssc&library=1','exam=ssc&progress=1','exam=ssc&metrics=1','exam=ssc&mocks=1','exam=ssc&mocks=1&series='+mock['profileId']]:
                urls.clear()
                with page.expect_response(lambda response: manifest_path in response.url and response.status==200):
                    page.goto(base+'exams.html?'+query,wait_until='domcontentloaded')
                if 'mocks=1&series=' in query:
                    expect(page.locator('[data-ssc-series]')).to_be_visible(timeout=30000)
                elif 'mocks=1' in query:
                    expect(page.locator('.ts-result')).to_contain_text('available series',timeout=30000)
                elif query == 'exam=ssc':
                    expect(page.locator('#exam-main')).to_contain_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",manifest['practiceQuestionCount'])+' original practice questions available.',timeout=30000)
                    expect(page.locator('#exam-main')).to_contain_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",manifest['mockQuestionCount'])+' additional mock questions.',timeout=30000)
                elif 'exam=ssc' in query:
                    expect(page.locator('#exam-main')).to_contain_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",manifest['questionCount']),timeout=30000)
                else:
                    expect(page.locator('.exam-family-count[data-family="ssc"]')).to_contain_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",manifest['questionCount']),timeout=30000)
                assert requested(urls)==['manifest.json'],(query,requested(urls))
                assert not any('ssc-catalog.json' in url for url in urls)
            urls.clear()
            page.goto(base+'exams.html?exam=ssc&library=1&chapter='+chapter['id'],wait_until='domcontentloaded')
            expect(page.locator('#ssc-question-reader')).to_contain_text('Question 1 / '+str(chapter['practiceCount']),timeout=30000)
            assert sorted(requested(urls))==sorted(['manifest.json']+[r['path'].rsplit('/',1)[-1] for r in chapter['practiceShards']])
            assert not any('ssc-catalog.json' in url for url in urls)
            nursing_before=page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).map(k=>[k,localStorage.getItem(k)]))""")
            before=page.evaluate("k=>localStorage.getItem(k)",attempt_key)
            bad=mock['sections'][-1]['path'].rsplit('/',1)[-1]; bad_url=base+shard_prefix+bad
            body=(site/'ssc-data/v2'/bad).read_bytes()
            tampered=bytes([body[0]^1])+body[1:]
            route_query='exam=ssc&mocks=1&series='+mock['profileId']+'&mock='+mock['id']
            for missing in (False,True):
                def failing(route):
                    if missing: return route.fulfill(status=404,body='Not found')
                    return route.fulfill(content_type='application/json',body=tampered)
                page.route(bad_url,failing); urls.clear()
                page.goto(base+'exams.html?'+route_query,wait_until='domcontentloaded')
                expect(page.locator('#ssc-mock-reader [role=alert]')).to_be_visible(timeout=30000)
                expect(page.get_by_role('button',name='Open Mock Test',exact=True)).to_have_count(0)
                unchanged(page,before)
                assert sorted(requested(urls))==sorted(['manifest.json']+[r['path'].rsplit('/',1)[-1] for r in mock['sections']])
                assert not any('ssc-catalog.json' in url for url in urls)
                page.unroute(bad_url)
            urls.clear()
            page.get_by_role('button',name='Retry',exact=True).click()
            expect(page.get_by_role('button',name='Open Mock Test',exact=True)).to_be_visible(timeout=30000)
            assert requested(urls)==[bad],requested(urls)
            unchanged(page,before)
            # Create only isolated test snapshots; the migration itself never
            # modifies any student history or writes a new saved attempt.
            saved=page.evaluate("""({data,mock,key})=>{const S=SarkariPeSSCData,now=Date.now();const active=S.makeAttempt(data,mock,now,'flexible');S.choose(active,0,active.questionOrder[0].answer,now);S.pause(active,now);S.save(localStorage,active);const done=S.makeAttempt(data,mock,now,'strict');S.choose(done,0,done.questionOrder[0].answer,now);S.finish(done,now);S.save(localStorage,done);return {active:active.id,done:done.id,raw:localStorage.getItem(key)}}""",{"data":data,"mock":mock['id'],"key":attempt_key})
            def unavailable(route): return route.abort()
            page.route(base+shard_prefix+'*',unavailable)
            urls.clear()
            page.goto(base+'exams.html?'+route_query+'&attempt='+saved['active'],wait_until='domcontentloaded')
            expect(page.locator('.ssc-mock-exam')).to_have_attribute('data-ssc-mode','flexible',timeout=30000)
            expect(page.get_by_role('button',name='Resume Timer',exact=True)).to_be_visible()
            assert urlsplit(page.url).path.endswith('/ssc/mock-tests/saved/') and saved['active'] not in page.url
            assert requested(urls)==[],requested(urls)
            unchanged(page,saved['raw'])
            urls.clear()
            page.goto(base+'exams.html?'+route_query+'&attempt='+saved['done'],wait_until='domcontentloaded')
            expect(page.locator('#ssc-mock-result')).to_be_visible(timeout=30000)
            expect(page.locator('#ssc-mock-result')).to_have_attribute('data-score','2')
            assert urlsplit(page.url).path.endswith('/ssc/mock-tests/saved/') and 'result=1' in page.url and saved['done'] not in page.url
            assert requested(urls)==[],requested(urls)
            unchanged(page,saved['raw'])
            page.reload(wait_until='domcontentloaded')
            expect(page.locator('#ssc-mock-result')).to_have_attribute('data-score','2',timeout=30000)
            assert requested(urls)==[],requested(urls)
            unchanged(page,saved['raw'])
            assert page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).map(k=>[k,localStorage.getItem(k)]))""")==nursing_before
            page.goto(base+'exams.html?'+route_query+'&result=1&attempt='+saved['active'],wait_until='domcontentloaded')
            expect(page.locator('.ssc-mock-error')).to_contain_text('No matching completed result',timeout=30000)
            expect(page.locator('.ssc-mock-exam')).to_have_count(0)
            assert saved['active'] not in page.url
            unchanged(page,saved['raw'])
            # An explicit failed selection must stay failed after refresh,
            # even while a different completed result exists for this paper.
            page.reload(wait_until='domcontentloaded')
            expect(page.locator('.ssc-mock-error')).to_contain_text('No matching completed result',timeout=30000)
            unchanged(page,saved['raw'])
            malformed=base+'ssc/mock-tests/saved/?'+urlencode({'series':mock['profileId'],'mock':mock['id']})
            for suffix in ('&result=1&result=1','&result=invalid','&result='):
                page.goto(malformed+suffix,wait_until='domcontentloaded')
                expect(page.get_by_text('This test or saved attempt is unavailable.',exact=False)).to_be_visible(timeout=30000)
                expect(page.locator('.ssc-mock-exam,#ssc-mock-result')).to_have_count(0)
                unchanged(page,saved['raw'])
            # A historical, valid snapshot with a paper ID absent from the current
            # package must remain recoverable after a real reload of the static fallback.
            unlisted=page.evaluate("""({key,mock})=>{const S=SarkariPeSSCData,rows=S.load(localStorage),old=rows.filter(a=>a.mockId===mock),id=old[0].profileId+'-mock-999';for(const [index,a] of old.entries()){const copy=JSON.parse(JSON.stringify(a));copy.id='synthetic-unlisted-'+index;copy.mockId=id;S.save(localStorage,copy)}return {id,raw:localStorage.getItem(key)}}""",{"key":attempt_key,"mock":mock['id']})
            assert not any(m['id']==unlisted['id'] for m in data['mocks'])
            unlisted_route=base+'ssc/mock-tests/saved/?'+urlencode({'series':mock['profileId'],'mock':unlisted['id']})
            page.goto(unlisted_route,wait_until='domcontentloaded')
            expect(page.get_by_role('button',name='Resume Timer',exact=True)).to_be_visible(timeout=30000)
            assert 'synthetic-unlisted-' not in page.url
            page.reload(wait_until='domcontentloaded')
            expect(page.get_by_role('button',name='Resume Timer',exact=True)).to_be_visible(timeout=30000)
            unchanged(page,unlisted['raw'])
            page.goto(unlisted_route+'&result=1',wait_until='domcontentloaded')
            expect(page.locator('#ssc-mock-result')).to_have_attribute('data-score','2',timeout=30000)
            page.reload(wait_until='domcontentloaded')
            expect(page.locator('#ssc-mock-result')).to_have_attribute('data-score','2',timeout=30000)
            unchanged(page,unlisted['raw'])
            assert 'synthetic-unlisted-' not in page.url
            page.evaluate("([k,v])=>localStorage.setItem(k,v)",[attempt_key,saved['raw']])
            unchanged(page,saved['raw'])
            page.goto(base+'ssc/mock-tests/'+mock['id']+'/result/',wait_until='domcontentloaded')
            expect(page.locator('#ssc-mock-result')).to_have_attribute('data-score','2',timeout=30000)
            assert not urlsplit(page.url).query and saved['done'] not in page.url
            unchanged(page,saved['raw'])
            # Shared Saved/Resume never loads the full Nursing inventory or
            # an SSC manifest/shard; the existing snapshot IDs remain usable.
            # Nursing Resume alone reads the small title/hidden-flags projection.
            summary=json.loads((site/'study-home-metrics.json').read_bytes())
            bank=next(r for c in summary['chapters'] for r in c['records'] if r.get('category')=='mcq' and r.get('scoreable',0)>0)
            resource=summary['resources'][bank['path']]
            hidden=next((p for p,m in summary['resources'].items() if p.endswith('-Topic-Coverage-Map.md') and m.get('type')=='Study guide' and m.get('slots')==0 and not m.get('draft') and not m.get('historical')),None)
            assert hidden, "Expected a verified non-learning editorial map in the built projection"
            local_snapshot=page.evaluate("""({p,hidden})=>{const marks=JSON.stringify([{path:p,stem:'Cross-exam saved fixture',questionKey:'fixture-key'}]),recent=JSON.stringify([{path:hidden},{path:p}]);localStorage.setItem('nursing-marks-v1',marks);localStorage.setItem('nursing-recent-v1',recent);localStorage.setItem('nursing-last',p);return [marks,recent,p]}""",{"p":bank['path'],"hidden":hidden})
            page.route(base+'study-metrics.json',unavailable)
            def local_history_unchanged():
                unchanged(page,saved['raw'])
                assert page.evaluate("""()=>['nursing-marks-v1','nursing-recent-v1','nursing-last'].map(k=>localStorage.getItem(k))""")==local_snapshot
            urls.clear()
            page.goto(base+'exams.html?exam=all&saved=1',wait_until='domcontentloaded')
            expect(page.locator('#saved-page .saved-stem')).to_have_text('Cross-exam saved fixture')
            expect(page.locator('#workspace-startup')).to_have_count(0)
            assert page.locator('#saved-page .saved-stem').evaluate("""(a,path)=>{const u=new URL(a.href),p=u.searchParams;return !p.has('doc')&&p.has('study')&&!p.get('study').endsWith('.md')&&SarkariPeStudyRoutes.sourceFromURL(u)===path&&p.get('question')==='Cross-exam saved fixture'}""",bank['path'])
            assert page.locator('#saved-page .saved-practice-link').evaluate("""(a,path)=>{const u=new URL(a.href),p=u.searchParams;return !p.has('doc')&&p.has('study')&&!p.get('study').endsWith('.md')&&SarkariPeStudyRoutes.sourceFromURL(u)===path&&p.get('question')==='Cross-exam saved fixture'&&p.get('session')==='saved'&&p.get('questionKey')==='fixture-key'}""",bank['path'])
            assert requested(urls)==[] and not any(u.split('?')[0].endswith('/study-metrics.json') or u.split('?')[0].endswith('/study-home-metrics.json') for u in urls),urls
            local_history_unchanged();no_overflow(page)
            urls.clear()
            page.goto(base+'exams.html?exam=all&resume=1',wait_until='domcontentloaded')
            expect(page.locator('#resume-page .recent-entry')).to_have_count(3)
            expect(page.locator('#resume-page .recent-title').filter(has_text=resource['title'])).to_have_count(1)
            expect(page.locator('#resume-page .recent-title').filter(has_text=summary['resources'][hidden]['title'])).to_have_count(0)
            expect(page.locator('#workspace-startup')).to_have_count(0)
            assert page.locator('#resume-page .recent-card').evaluate_all("""as=>as.map(a=>new URL(a.href)).filter(u=>u.pathname.includes('/ssc/mock-tests/saved/')).map(u=>u.searchParams.get('mock')+':'+u.searchParams.get('result')).sort()""")==sorted([mock['id']+':null',mock['id']+':1'])
            nursing_link=page.locator('#resume-page .recent-card').filter(has_text=resource['title'])
            assert nursing_link.evaluate("""(a,path)=>{const u=new URL(a.href),p=u.searchParams;return !p.has('doc')&&p.has('study')&&!p.get('study').endsWith('.md')&&SarkariPeStudyRoutes.sourceFromURL(u)===path}""",bank['path'])
            # The alias's exact source, not a guessed native URL, is resolved against the built manifest.
            route_manifest=json.loads((site/'native-nursing-study-routes.json').read_bytes())
            expected_route=next(route for route,path in route_manifest['routes'].items() if path==bank['path'])
            assert nursing_link.evaluate("""(a,manifest)=>SarkariPeStudyRoutes.publishedLegacyDestination(a.href,manifest,document.baseURI)?.pathname""",route_manifest)==expected_route
            assert requested(urls)==[] and not any(u.split('?')[0].endswith('/study-metrics.json') for u in urls),urls
            assert sum(u.split('?')[0].endswith('/study-home-metrics.json') for u in urls)==1,urls
            local_history_unchanged();no_overflow(page)
            # Home previews reuse the same exact clean links without learner-history writes.
            page.goto(base+'exams.html?exam=all',wait_until='domcontentloaded')
            home_link=page.locator('.recent-card').filter(has_text=resource['title'])
            expect(home_link).to_have_count(1,timeout=30000)
            assert home_link.evaluate("""(a,path)=>{const u=new URL(a.href),p=u.searchParams;return !p.has('doc')&&p.has('study')&&!p.get('study').endsWith('.md')&&SarkariPeStudyRoutes.sourceFromURL(u)===path}""",bank['path'])
            local_history_unchanged();no_overflow(page)
            print(f'SSC v2 {width}x{height}: metadata-only overview, selected shards, corrupt/missing failure, retry, snapshot-only offline resume/results passed.',flush=True)

def verify_ssc_published_mock(browser):
    """Check four actual SSC mocks in fresh local browser contexts, without interception."""
    data=json.loads((site/"ssc-catalog.json").read_bytes())
    manifest=json.loads((site/'ssc-data/v2/manifest.json').read_bytes())
    assert data["questionCount"]==len(data["questions"])==manifest["questionCount"]
    assert data["practiceQuestionCount"]==manifest["practiceQuestionCount"] and data["mockQuestionCount"]==manifest["mockQuestionCount"]
    assert data["questionCount"]==data["practiceQuestionCount"]+data["mockQuestionCount"]
    assert len(data["mocks"])==len(manifest["mocks"]) and len(data["mocks"])>=4
    assert len({qid for m in data["mocks"] for qid in m["questionIds"]})==data["mockQuestionCount"]
    mock,mock02,mock03,mock04=data["mocks"][:4]
    ssc_series={m["seriesId"] for m in data["mocks"]}
    cgl_mocks=[m for m in data["mocks"] if m["seriesId"]=="cgl-2026-tier1"]
    assert mock["id"]=="cgl-2026-tier1-mock-01" and len(mock["questionIds"])==100
    assert mock02["id"]=="cgl-2026-tier1-mock-02" and len(mock02["questionIds"])==100
    assert mock03["id"]=="cgl-2026-tier1-mock-03" and len(mock03["questionIds"])==100
    assert mock04["id"]=="cgl-2026-tier1-mock-04" and len(mock04["questionIds"])==100
    assert len(set(mock["questionIds"]+mock02["questionIds"]+mock03["questionIds"]+mock04["questionIds"]))==400
    by_id={q["id"]:q for q in data["questions"]}
    first,second=[by_id[qid] for qid in mock["questionIds"][:2]]
    assert first["id"]=="ssc:cgl-t1-m01-r01" and second["id"]=="ssc:cgl-t1-m01-r02"
    new_first,new_second=[by_id[qid] for qid in mock02["questionIds"][:2]]
    assert new_first["id"]=="ssc:cgl-t1-m02-r01" and new_second["id"]=="ssc:cgl-t1-m02-r02"
    attempt_key="sarkaripe-exam:ssc:attempts:v1"
    for width,height in [(1440,900),(390,844)]:
        with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce",service_workers="block") as context:
            page=context.new_page()
            page.goto(base+"exams.html?exam=ssc&mocks=1",wait_until="domcontentloaded")
            series=page.locator('.ts-card[data-series-id="cgl-2026-tier1"]')
            expect(series).to_be_visible(timeout=30000)
            expect(series).to_contain_text("100")
            expect(series).to_contain_text("60 min")
            expect(page.locator(".ts-result")).to_have_text(f"{len(ssc_series)} available series")
            for series_id in ssc_series:
                representative=next(m for m in data["mocks"] if m["seriesId"]==series_id)
                published_series=page.locator(f'.ts-card[data-series-id="{series_id}"]')
                expect(published_series).to_be_visible()
                expect(published_series).to_contain_text(representative["seriesTitle"])
                expect(published_series.get_by_role("link",name="Open Series ›",exact=True)).to_have_attribute("href","./ssc/mock-tests/"+representative["seriesId"]+"/")
            nursing=page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")
            series.get_by_role("link",name="Open Series ›",exact=True).click()
            expect(page.locator('[data-ssc-series="cgl-2026-tier1"]')).to_be_visible(timeout=30000)
            expect(page.locator("[data-ssc-mock]")).to_have_count(len(cgl_mocks))
            expect(page.locator(".ssc-mock-series-heading")).to_contain_text("SSC CGL 2027 preparation · Free mock tests")
            expect(page.locator("[data-ssc-mock] .exam-series-card-meta")).to_have_count(len(cgl_mocks))
            expect(page.locator("[data-ssc-mock] .exam-series-card-meta").filter(has_text="SSC CGL 2027 preparation")).to_have_count(0)
            expect(page.locator('[data-upcoming-family="ssc"]')).to_contain_text("More SSC mock tests are in preparation.")
            for published in cgl_mocks:
                expect(page.locator(f'[data-ssc-mock="{published["id"]}"]')).to_contain_text(expected_ssc_mock_title(published))
            expect(page.locator('[data-ssc-mock="cgl-2026-tier1-mock-04"]')).to_contain_text(expected_ssc_mock_title(mock04))
            expect(page.locator('[data-ssc-mock="cgl-2026-tier1-mock-03"]')).to_contain_text(expected_ssc_mock_title(mock03))
            expect(page.locator('[data-ssc-mock="cgl-2026-tier1-mock-02"]')).to_contain_text(expected_ssc_mock_title(mock02))
            test=page.locator('[data-ssc-mock="cgl-2026-tier1-mock-01"]')
            expect(test).to_contain_text(expected_ssc_mock_title(mock))
            test.get_by_text("Open Mock Test",exact=True).click()
            expect(page.locator("#ssc-mock-reader")).to_be_visible(timeout=30000)
            page.get_by_role("button",name="Open Mock Test",exact=True).click()
            dialog=page.locator("dialog.exam-instructions[open]")
            expect(dialog.get_by_role("heading",name="General instructions",exact=True)).to_be_visible()
            dialog.get_by_role("button",name="Next",exact=True).click()
            expect(dialog.locator('input[name="exam-instructions-mode"][value="strict"]')).to_be_checked()
            ready_button=dialog.get_by_role("button",name="I am ready to begin",exact=True)
            expect(ready_button).to_be_disabled()
            dialog.get_by_role("checkbox",name="I have read and understood the instructions.").check()
            ready_button.click()
            active=page.locator(".ssc-mock-exam")
            expect(active).to_have_attribute("data-ssc-mode","strict",timeout=30000)
            expect(page.locator(".exam-rank-notice")).to_have_count(0)
            expect(active.locator(".ssc-mock-stem")).to_have_text(first["text"])
            for i,opt in enumerate(first["options"]):
                expect(active.locator(".ssc-option-text").nth(i)).to_have_text("ABCD"[i]+". "+opt)
            expect(active).not_to_contain_text(first["optionRationales"][first["answer"]])
            active.locator("input[name=ssc-mock-choice]").nth(first["answer"]).check()
            page.get_by_role("button",name="Next Question",exact=True).click()
            expect(active.locator(".ssc-mock-stem")).to_have_text(second["text"])
            active.locator("input[name=ssc-mock-choice]").nth((second["answer"]+1)%4).check()
            submit_full_mock(page,cancel_first=True)
            result=page.locator("#ssc-mock-result")
            expect(result).to_be_visible(timeout=10000)
            for key,value in [("right","1"),("wrong","1"),("blank","98"),("score","1.5")]:
                expect(result).to_have_attribute("data-"+key,value)
            record=page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
            assert len(record)==1 and record[0]["completedAt"] is not None
            assert [q["id"] for q in record[0]["questionOrder"]]==mock["questionIds"]
            expect(result.locator(".ssc-mock-review-card").first).to_contain_text(first["text"])
            page.reload(wait_until="domcontentloaded")
            expect(result).to_have_attribute("data-score","1.5",timeout=30000)
            assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)[0]["result"]==record[0]["result"]
            no_overflow(page)
            # Start the second actual mock in the same isolated context; preserve first completed history.
            page.goto(base+"exams.html?exam=ssc&mocks=1&series=cgl-2026-tier1",wait_until="domcontentloaded")
            test=page.locator('[data-ssc-mock="cgl-2026-tier1-mock-02"]')
            expect(test).to_contain_text(expected_ssc_mock_title(mock02))
            test.get_by_text("Open Mock Test",exact=True).click()
            expect(page.locator("#ssc-mock-reader")).to_be_visible(timeout=30000)
            page.get_by_role("button",name="Open Mock Test",exact=True).click()
            dialog=page.locator("dialog.exam-instructions[open]")
            expect(dialog.get_by_role("heading",name="General instructions",exact=True)).to_be_visible()
            dialog.get_by_role("button",name="Next",exact=True).click()
            expect(dialog.locator('input[name="exam-instructions-mode"][value="strict"]')).to_be_checked()
            ready_button=dialog.get_by_role("button",name="I am ready to begin",exact=True)
            expect(ready_button).to_be_disabled()
            dialog.get_by_role("checkbox",name="I have read and understood the instructions.").check()
            ready_button.click()
            active=page.locator(".ssc-mock-exam")
            expect(active).to_have_attribute("data-ssc-mode","strict",timeout=30000)
            expect(active.locator(".ssc-mock-stem")).to_have_text(new_first["text"])
            for i,opt in enumerate(new_first["options"]):
                expect(active.locator(".ssc-option-text").nth(i)).to_have_text("ABCD"[i]+". "+opt)
            expect(active).not_to_contain_text(new_first["optionRationales"][new_first["answer"]])
            active.locator("input[name=ssc-mock-choice]").nth(new_first["answer"]).check()
            page.get_by_role("button",name="Next Question",exact=True).click()
            expect(active.locator(".ssc-mock-stem")).to_have_text(new_second["text"])
            active.locator("input[name=ssc-mock-choice]").nth((new_second["answer"]+1)%4).check()
            submit_full_mock(page,cancel_first=True)
            result=page.locator("#ssc-mock-result")
            expect(result).to_be_visible(timeout=10000)
            for key,value in [("right","1"),("wrong","1"),("blank","98"),("score","1.5")]:
                expect(result).to_have_attribute("data-"+key,value)
            results=page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
            assert len(results)==2
            by_mock={r["mockId"]:r for r in results}
            assert by_mock[mock["id"]]==record[0],"M02 modified M01 history"
            assert [q["id"] for q in by_mock[mock02["id"]]["questionOrder"]]==mock02["questionIds"]
            expect(result.locator(".ssc-mock-review-card").first).to_contain_text(new_first["text"])
            page.reload(wait_until="domcontentloaded")
            expect(result).to_have_attribute("data-score","1.5",timeout=30000)
            assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)==results
            no_overflow(page)
            # M03: actual strict and flexible modes, with distinct question IDs for unique study activity.
            for mode,indices in (("strict",(0,1)),("flexible",(98,99))):
                prior=page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
                page.goto(base+"exams.html?exam=ssc&mocks=1&series=cgl-2026-tier1",wait_until="domcontentloaded")
                test=page.locator('[data-ssc-mock="cgl-2026-tier1-mock-03"]')
                expect(test).to_contain_text(expected_ssc_mock_title(mock03))
                test.get_by_text("Open Mock Test",exact=True).click()
                expect(page.locator("#ssc-mock-reader")).to_be_visible(timeout=30000)
                page.get_by_role("button",name="Open Mock Test",exact=True).click()
                dialog=page.locator("dialog.exam-instructions[open]")
                expect(dialog.get_by_role("heading",name="General instructions",exact=True)).to_be_visible()
                dialog.get_by_role("button",name="Next",exact=True).click()
                dialog.locator(f'input[name="exam-instructions-mode"][value="{mode}"]').check()
                ready_button=dialog.get_by_role("button",name="I am ready to begin",exact=True)
                expect(ready_button).to_be_disabled()
                dialog.get_by_role("checkbox",name="I have read and understood the instructions.").check()
                ready_button.click()
                active=page.locator(".ssc-mock-exam")
                expect(active).to_have_attribute("data-ssc-mode",mode,timeout=30000)
                for pos,i in enumerate(indices):
                    q=by_id[mock03["questionIds"][i]]
                    if i!=0:
                        active.locator(f'[data-question-index="{i}"]').click()
                    expect(active.locator(".ssc-mock-stem")).to_have_text(q["text"])
                    for j,opt in enumerate(q["options"]):
                        expect(active.locator(".ssc-option-text").nth(j)).to_have_text("ABCD"[j]+". "+opt)
                    expect(active).not_to_contain_text(q["optionRationales"][q["answer"]])
                    active.locator("input[name=ssc-mock-choice]").nth((q["answer"]+pos)%4).check()
                submit_full_mock(page,cancel_first=True)
                result=page.locator("#ssc-mock-result")
                expect(result).to_be_visible(timeout=10000)
                for key,value in [("right","1"),("wrong","1"),("blank","98"),("score","1.5")]:
                    expect(result).to_have_attribute("data-"+key,value)
                records=page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
                assert len(records)==len(prior)+1
                by_attempt={a["id"]:a for a in records}
                assert all(by_attempt[a["id"]]==a for a in prior),"M03 changed earlier mock history"
                fresh=[a for a in records if a["id"] not in {p["id"] for p in prior}][0]
                assert fresh["mockId"]==mock03["id"] and fresh["mode"]==mode
                assert [q["id"] for q in fresh["questionOrder"]]==mock03["questionIds"]
                assert set(fresh["answers"])=={mock03["questionIds"][i] for i in indices}
                page.reload(wait_until="domcontentloaded")
                expect(result).to_have_attribute("data-score","1.5",timeout=30000)
                assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)==records
                no_overflow(page)
            # M04: actual strict and flexible modes, with distinct question IDs for unique study activity.
            for mode,indices in (("strict",(0,1)),("flexible",(98,99))):
                prior=page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
                page.goto(base+"exams.html?exam=ssc&mocks=1&series=cgl-2026-tier1",wait_until="domcontentloaded")
                test=page.locator('[data-ssc-mock="cgl-2026-tier1-mock-04"]')
                expect(test).to_contain_text(expected_ssc_mock_title(mock04))
                test.get_by_text("Open Mock Test",exact=True).click()
                expect(page.locator("#ssc-mock-reader")).to_be_visible(timeout=30000)
                page.get_by_role("button",name="Open Mock Test",exact=True).click()
                dialog=page.locator("dialog.exam-instructions[open]")
                expect(dialog.get_by_role("heading",name="General instructions",exact=True)).to_be_visible()
                dialog.get_by_role("button",name="Next",exact=True).click()
                dialog.locator(f'input[name="exam-instructions-mode"][value="{mode}"]').check()
                ready_button=dialog.get_by_role("button",name="I am ready to begin",exact=True)
                expect(ready_button).to_be_disabled()
                dialog.get_by_role("checkbox",name="I have read and understood the instructions.").check()
                ready_button.click()
                active=page.locator(".ssc-mock-exam")
                expect(active).to_have_attribute("data-ssc-mode",mode,timeout=30000)
                for pos,i in enumerate(indices):
                    q=by_id[mock04["questionIds"][i]]
                    if i!=0:
                        active.locator(f'[data-question-index="{i}"]').click()
                    expect(active.locator(".ssc-mock-stem")).to_have_text(q["text"])
                    for j,opt in enumerate(q["options"]):
                        expect(active.locator(".ssc-option-text").nth(j)).to_have_text("ABCD"[j]+". "+opt)
                    expect(active).not_to_contain_text(q["optionRationales"][q["answer"]])
                    active.locator("input[name=ssc-mock-choice]").nth((q["answer"]+pos)%4).check()
                submit_full_mock(page,cancel_first=True)
                result=page.locator("#ssc-mock-result")
                expect(result).to_be_visible(timeout=10000)
                for key,value in [("right","1"),("wrong","1"),("blank","98"),("score","1.5")]:
                    expect(result).to_have_attribute("data-"+key,value)
                records=page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
                assert len(records)==len(prior)+1
                by_attempt={a["id"]:a for a in records}
                assert all(by_attempt[a["id"]]==a for a in prior),"M04 changed earlier mock history"
                fresh=[a for a in records if a["id"] not in {p["id"] for p in prior}][0]
                assert fresh["mockId"]==mock04["id"] and fresh["mode"]==mode
                assert [q["id"] for q in fresh["questionOrder"]]==mock04["questionIds"]
                assert set(fresh["answers"])=={mock04["questionIds"][i] for i in indices}
                page.reload(wait_until="domcontentloaded")
                expect(result).to_have_attribute("data-score","1.5",timeout=30000)
                assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)==records
                no_overflow(page)
            page.goto(base+"exams.html?exam=ssc&library=1",wait_until="domcontentloaded")
            expect(page.get_by_role("link",name="Arithmetic",exact=False).first).to_be_visible(timeout=30000)
            practice_chapters={"quant-arithmetic","reasoning-logical","english-grammar","english-vocabulary","english-comprehension","ga-history","ga-polity","ga-economy","ga-science","ga-geography","ga-culture","quant-number-system","quant-algebra","quant-geometry","quant-mensuration","quant-trigonometry","quant-data-interpretation","ga-neighbours","ga-static"}
            expect(page.get_by_role("link",name="General Intelligence and Reasoning",exact=False).first).to_be_visible()
            for chapter in data["chapters"]:
                if chapter["id"] not in practice_chapters:
                    expect(page.locator('a[href*="chapter='+chapter["id"]+'"]')).to_have_count(0)
            page.goto(base+"exams.html?exam=ssc&library=1&chapter=quant-arithmetic",wait_until="domcontentloaded")
            reader=page.locator("#ssc-question-reader")
            expect(reader).to_contain_text("Question 1 / 40",timeout=30000)
            expect(reader).to_contain_text(by_id["ssc:arith-p01-001"]["text"])
            expect(reader).not_to_contain_text(first["text"])
            assert page.evaluate("()=>localStorage.getItem('sarkaripe-exam:ssc:practice:v1')") is None
            # Verify the previously published practice banks and all nine new chapter routes through actual data.
            attempts_before=page.evaluate("k=>localStorage.getItem(k)",attempt_key)
            for chapter,topic,question_id,count in (
                ("quant-arithmetic","time-distance","ssc:arith-p02-001",11),
                ("reasoning-logical",None,"ssc:reasoning-practice-001-001",40),
                ("reasoning-logical","date-city-matching","ssc:reasoning-practice-002-005",1),
                ("quant-number-system",None,"ssc:quant-foundation-p01-001",6),
                ("quant-algebra",None,"ssc:quant-foundation-p01-004",4),
                ("quant-geometry",None,"ssc:quant-foundation-p01-006",12),
                ("quant-mensuration",None,"ssc:quant-foundation-p01-007",4),
                ("quant-trigonometry",None,"ssc:quant-foundation-p01-014",11),
                ("quant-data-interpretation",None,"ssc:quant-foundation-p01-008",3),
                ("english-grammar",None,"ssc:english-p01-001",10),
                ("english-vocabulary",None,"ssc:english-p01-003",16),
                ("english-comprehension",None,"ssc:english-p01-008",14),
                ("ga-history",None,"ssc:ga-p01-001",4),
                ("ga-polity",None,"ssc:ga-p01-006",13),
                ("ga-economy",None,"ssc:ga-p01-007",sum(q.get("purpose","practice")=="practice" and q["chapterId"]=="ga-economy" for q in data["questions"])),
                ("ga-science",None,"ssc:ga-p01-004",4),
                ("ga-geography",None,"ssc:ga-p01-005",sum(q.get("purpose","practice")=="practice" and q["chapterId"]=="ga-geography" for q in data["questions"])),
                ("ga-culture",None,"ssc:ga-p01-003",12),
                ("ga-neighbours",None,"ssc:ga-neighbours-p01-001",10),
                ("ga-static",None,"ssc:ga-static-p01-001",10),
                ("quant-geometry","line-angles","ssc:quant-geo-trig-p01-001",1),
                ("quant-trigonometry","right-triangle-ratios","ssc:quant-geo-trig-p01-011",1),
                ("english-vocabulary","idioms","ssc:english-comprehension-vocabulary-p01-008",1),
                ("ga-polity","directive-principles","ssc:ga-polity-p01-001",1),
                ("ga-culture","buddhist-architecture","ssc:ga-culture-p01-001",1),
            ):
                params={"exam":"ssc","library":"1","chapter":chapter}
                if topic: params["topic"]=topic
                page.goto(base+"exams.html?"+urlencode(params),wait_until="domcontentloaded")
                reader=page.locator("#ssc-question-reader")
                expect(reader).to_contain_text(f"Question 1 / {count}",timeout=30000)
                item=by_id[question_id]
                expect(reader).to_contain_text(item["text"])
                expect(reader).not_to_contain_text(first["text"])
                reader.locator("input[type=radio]").nth(item["answer"]).check()
                page.get_by_role("button",name="Check answer",exact=True).click()
                expect(reader.locator(".quiz-feedback")).to_contain_text("Correct")
                assert page.evaluate("id=>JSON.parse(localStorage.getItem('sarkaripe-exam:ssc:practice:v1')||'[]').some(r=>r.id===id&&r.correct===true)",question_id)
                assert page.evaluate("k=>localStorage.getItem(k)",attempt_key)==attempts_before,"Practice changed completed mock history"
                no_overflow(page)
            practice_ids=page.evaluate("()=>JSON.parse(localStorage.getItem('sarkaripe-exam:ssc:practice:v1')||'[]').map(r=>r.id)")
            assert sorted(practice_ids)==sorted(["ssc:arith-p02-001","ssc:reasoning-practice-001-001","ssc:reasoning-practice-002-005","ssc:quant-foundation-p01-001","ssc:quant-foundation-p01-004","ssc:quant-foundation-p01-006","ssc:quant-foundation-p01-007","ssc:quant-foundation-p01-014","ssc:quant-foundation-p01-008","ssc:english-p01-001","ssc:english-p01-003","ssc:english-p01-008","ssc:ga-p01-001","ssc:ga-p01-006","ssc:ga-p01-007","ssc:ga-p01-004","ssc:ga-p01-005","ssc:ga-p01-003","ssc:ga-neighbours-p01-001","ssc:ga-static-p01-001","ssc:quant-geo-trig-p01-001","ssc:quant-geo-trig-p01-011","ssc:english-comprehension-vocabulary-p01-008","ssc:ga-polity-p01-001","ssc:ga-culture-p01-001"])
            study=page.evaluate("""data=>({practice:SarkariPeSSCData.practiceSummary(localStorage,data).daily,all:SarkariPeSSCData.activitySummary(localStorage,data).daily})""",data)
            assert study["practice"]["solved"]==25 and study["practice"]["correct"]==25
            assert study["all"]["solved"]==37 and study["all"]["graded"]==37
            assert page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")==nursing
            no_overflow(page)
            print(f"SSC four real 100-question mocks and practice banks {width}x{height}: exact published entry, options, score, reload, practice isolation and separate counts passed.",flush=True)
            # The separately published CHSL series uses its own profile and exact section order.
            chsl_mocks=[m for m in data["mocks"] if m["seriesId"]=="chsl-2026-tier1"]
            if chsl_mocks:
                chsl=next(m for m in chsl_mocks if m["id"]=="chsl-2026-tier1-mock-01")
                assert chsl["profileId"]=="chsl-2026-tier1"
                previous=page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
                practice_before=page.evaluate("()=>localStorage.getItem('sarkaripe-exam:ssc:practice:v1')")
                page.goto(base+"exams.html?exam=ssc&mocks=1&series=chsl-2026-tier1",wait_until="domcontentloaded")
                expect(page.locator('[data-ssc-series="chsl-2026-tier1"]')).to_be_visible(timeout=30000)
                expect(page.locator("[data-ssc-mock]")).to_have_count(len(chsl_mocks))
                expect(page.locator('[data-ssc-mock="cgl-2026-tier1-mock-01"]')).to_have_count(0)
                card=page.locator(f'[data-ssc-mock="{chsl["id"]}"]')
                expect(card).to_contain_text(expected_ssc_mock_title(chsl))
                card.get_by_text("Open Mock Test",exact=True).click()
                expect(page.locator("#ssc-mock-reader")).to_be_visible(timeout=30000)
                page.get_by_role("button",name="Open Mock Test",exact=True).click()
                dialog=page.locator("dialog.exam-instructions[open]")
                expect(dialog.get_by_role("heading",name="General instructions",exact=True)).to_be_visible()
                dialog.get_by_role("button",name="Next",exact=True).click()
                expect(dialog.locator('input[name="exam-instructions-mode"][value="strict"]')).to_be_checked()
                dialog.get_by_role("checkbox",name="I have read and understood the instructions.").check()
                dialog.get_by_role("button",name="I am ready to begin",exact=True).click()
                active=page.locator(".ssc-mock-exam")
                expect(active).to_have_attribute("data-ssc-mode","strict",timeout=30000)
                item=by_id[chsl["questionIds"][0]]
                assert item["id"]=="ssc:chsl-t1-m01-e01"
                expect(active.locator(".ssc-mock-stem")).to_have_text(item["text"])
                for option_index,option in enumerate(item["options"]):
                    expect(active.locator(".ssc-option-text").nth(option_index)).to_have_text("ABCD"[option_index]+". "+option)
                expect(active).not_to_contain_text(item["optionRationales"][item["answer"]])
                active.locator("input[name=ssc-mock-choice]").nth(item["answer"]).check()
                submit_full_mock(page,cancel_first=True)
                result=page.locator("#ssc-mock-result")
                expect(result).to_have_attribute("data-score","2",timeout=30000)
                expect(result).to_have_attribute("data-right","1")
                expect(result).to_have_attribute("data-blank","99")
                after=page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
                assert len(after)==len(previous)+1
                after_by_id={a["id"]:a for a in after}
                assert all(after_by_id[a["id"]]==a for a in previous),"CHSL changed existing CGL history"
                fresh=next(a for a in after if a["id"] not in {x["id"] for x in previous})
                assert fresh["mockId"]==chsl["id"] and fresh["profileId"]=="chsl-2026-tier1"
                assert [q["id"] for q in fresh["questionOrder"]]==chsl["questionIds"]
                assert fresh["profileSnapshot"]["subjects"]==["english","reasoning","quant","general-awareness"]
                assert fresh["profileSnapshot"]["counts"]==[25,25,25,25] and fresh["profileSnapshot"]["mins"]==[15,15,15,15]
                assert [fresh["profileSnapshot"]["mark"],fresh["profileSnapshot"]["penalty"]]==[2,.5]
                page.reload(wait_until="domcontentloaded")
                expect(result).to_have_attribute("data-score","2",timeout=30000)
                assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)==after
                assert page.evaluate("()=>localStorage.getItem('sarkaripe-exam:ssc:practice:v1')")==practice_before
                assert page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")==nursing
                no_overflow(page)
                print(f"CHSL visible independent series, English-first snapshot, score and preserved CGL/Nursing/practice state {width}x{height} passed.",flush=True)



def verify_mts_grouped_mock(browser):
    """Real published MTS pattern with two timed windows, distinct scoring and preserved history."""
    from datetime import datetime, timezone
    data=json.loads((site/'ssc-catalog.json').read_bytes())
    mocks=[m for m in data['mocks'] if m['profileId']=='mts-2025-cbe']
    assert mocks, 'Reviewed MTS grouped-session mock is required'
    mock=next(m for m in mocks if m['id']=='mts-2025-cbe-mock-01')
    assert mock['questions']==90 and mock['minutes']==90 and mock['penalty'] is None
    assert mock['subjectPenalties']==[0,0,1,1]
    rows={q['id']:q for q in data['questions']}
    attempt_key='sarkaripe-exam:ssc:attempts:v1'
    for width,height in [(1440,900),(390,844)]:
        with browser.new_context(viewport={'width':width,'height':height},is_mobile=width<600,has_touch=width<600,reduced_motion='reduce',service_workers='block') as context:
            page=context.new_page()
            page.clock.install(time=datetime(2026,12,29,12,0,tzinfo=timezone.utc))
            page.goto(base+'exams.html?exam=ssc&mocks=1&series=mts-2025-cbe',wait_until='domcontentloaded')
            expect(page.locator('[data-ssc-series="mts-2025-cbe"]')).to_be_visible(timeout=30000)
            expect(page.locator('.exam-rank-notice')).to_be_visible()
            expect(page.locator('[data-ssc-mock]')).to_have_count(len(mocks))
            page.evaluate("""()=>localStorage.setItem('nursing-marks-v1','[]')""")
            nursing=page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")
            def begin(mode):
                page.locator(f'[data-ssc-mock="{mock["id"]}"]').get_by_text('Open Mock Test',exact=True).click()
                page.get_by_role('button',name='Open Mock Test',exact=True).click()
                dialog=page.locator('dialog.exam-instructions[open]')
                dialog.get_by_role('button',name='Next',exact=True).click()
                dialog.locator('input[name="exam-instructions-mode"][value="'+mode+'"]').check()
                expect(dialog.locator('.exam-instructions-facts')).to_contain_text('Session I: 0 · Session II: −1')
                expect(dialog).to_contain_text('90')
                expect(dialog.locator('.exam-instructions-facts')).to_contain_text('Session I: 120 · Session II: 150' if mode=='strict' else '270 combined practice')
                dialog.get_by_role('checkbox',name='I have read and understood the instructions.').check()
                dialog.get_by_role('button',name='I am ready to begin',exact=True).click()
                expect(page.locator('.ssc-mock-exam')).to_have_attribute('data-ssc-mode',mode,timeout=30000)
                expect(page.locator('.exam-rank-notice')).to_have_count(0)
            def select(index,correct):
                active=page.locator('.ssc-mock-exam')
                if int(active.get_attribute('data-ssc-question-index'))!=index:
                    details=active.locator('.exam-simulator-palette-disclosure')
                    if details.count() and details.get_attribute('open') is None:
                        details.locator('summary').click()
                    active.locator(f'[data-question-index="{index}"]').click()
                expect(active).to_have_attribute('data-ssc-question-index',str(index))
                q=rows[mock['questionIds'][index]]
                expect(active.locator('.ssc-mock-stem')).to_have_text(q['text'])
                active.locator('input[name=ssc-mock-choice]').nth(q['answer'] if correct else (q['answer']+1)%4).check()
            def attempts():
                return page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
            begin('strict')
            expect(page.locator('.ssc-mock-header-copy')).to_contain_text('Session 1 of 2')
            select(0,True);select(20,False)
            locked=page.locator('.ssc-mock-exam [data-question-index="40"]')
            if locked.count(): expect(locked).to_be_disabled()
            started=attempts()[0]['startedAt']
            page.clock.fast_forward(max(0,int(started+45*60000-page.evaluate('Date.now()'))+1100))
            expect(page.locator('.ssc-mock-header-copy')).to_contain_text('Session 2 of 2',timeout=10000)
            locked=page.locator('.ssc-mock-exam [data-question-index="20"]')
            if locked.count(): expect(locked).to_be_disabled()
            select(40,True);select(65,False)
            submit_full_mock(page,cancel_first=True)
            result=page.locator('#ssc-mock-result')
            expect(result).to_have_attribute('data-score','2',timeout=30000)
            expect(result).to_have_attribute('data-right','2')
            expect(result).to_contain_text('Session I · 3 / 120')
            expect(result).to_contain_text('Session II · 2 / 150')
            verify_result_share(page,'Session II merit practice score: 2 / 150','Strict simulation',native=False)
            strict=attempts()[0];assert strict['profileSnapshot']['mins']==[] and len(strict['profileSnapshot']['timedWindows'])==2
            page.reload(wait_until='domcontentloaded')
            expect(result).to_have_attribute('data-score','2',timeout=30000)
            assert attempts()==[strict]
            page.goto(base+'exams.html?exam=ssc&mocks=1&series=mts-2025-cbe',wait_until='domcontentloaded')
            begin('flexible')
            expect(page.locator('#ssc-mock-section-timer:visible')).to_have_count(0)
            select(89,True);select(0,True);select(20,False);select(40,False)
            page.get_by_role('button',name='Pause Timer',exact=True).click()
            paused=next(a for a in attempts() if a['mode']=='flexible')
            page.clock.fast_forward(60000)
            assert next(a for a in attempts() if a['mode']=='flexible')['elapsedMs']==paused['elapsedMs']
            page.get_by_role('button',name='Resume Timer',exact=True).click()
            submit_full_mock(page,cancel_first=True)
            expect(result).to_have_attribute('data-score','5',timeout=30000)
            expect(result).to_contain_text('Combined practice score')
            expect(result).to_contain_text('5 / 270')
            assert next(a for a in attempts() if a['mode']=='strict')==strict
            prior=attempts()
            page.goto(base+'exams.html?exam=ssc&mocks=1&series=mts-2025-cbe',wait_until='domcontentloaded')
            begin('strict')
            new_attempt=next(a for a in attempts() if a['id'] not in {x['id'] for x in prior})
            page.clock.fast_forward(max(0,int(new_attempt['startedAt']+90*60000-page.evaluate('Date.now()'))+1100))
            acknowledge_mock_completion(page,'#ssc-mock-result')
            expect(result).to_have_attribute('data-score','0',timeout=30000)
            expect(result).to_have_attribute('data-blank','90')
            finished=next(a for a in attempts() if a['id']==new_attempt['id'])
            assert finished['result']['elapsedMs']==90*60000 and finished['result']['blank']==90
            assert all(next(a for a in attempts() if a['id']==old['id'])==old for old in prior)
            assert page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")==nursing
            no_overflow(page)
            print(f'MTS real grouped sessions and strict/flexible score preservation {width}x{height} passed.',flush=True)


def verify_cpo_scalar_mock(browser):
    """Real CPO 2026 Paper I: four official scalar windows and immutable learner results."""
    from datetime import datetime, timezone
    data=json.loads((site/'ssc-catalog.json').read_bytes())
    cpo=[m for m in data['mocks'] if m['profileId']=='cpo-2026-paper1']
    assert cpo, 'Reviewed CPO Paper I candidate is required'
    mock=next(m for m in cpo if m['id']=='cpo-2026-paper1-mock-01')
    assert (mock['questions'],mock['minutes'],mock['correctMarks'],mock['penalty'])==(100,60,1,.25)
    assert 'timedWindows' not in mock and 'subjectPenalties' not in mock
    rows={q['id']:q for q in data['questions']}
    attempt_key='sarkaripe-exam:ssc:attempts:v1'
    for width,height in [(1440,900),(390,844)]:
        with browser.new_context(viewport={'width':width,'height':height},is_mobile=width<600,has_touch=width<600,reduced_motion='reduce',service_workers='block') as context:
            page=context.new_page()
            page.clock.install(time=datetime(2026,12,29,12,0,tzinfo=timezone.utc))
            series_url=base+'exams.html?exam=ssc&mocks=1&series=cpo-2026-paper1'
            page.goto(series_url,wait_until='domcontentloaded')
            expect(page.locator('[data-ssc-series="cpo-2026-paper1"]')).to_be_visible(timeout=30000)
            expect(page.locator('.exam-rank-notice')).to_be_visible()
            expect(page.locator('[data-ssc-mock]')).to_have_count(len(cpo))
            page.evaluate("""()=>localStorage.setItem('nursing-marks-v1','[]')""")
            nursing=page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")
            def attempts():
                return page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
            def begin(mode):
                page.locator(f'[data-ssc-mock="{mock["id"]}"]').get_by_text('Open Mock Test',exact=True).click()
                page.get_by_role('button',name='Open Mock Test',exact=True).click()
                dialog=page.locator('dialog.exam-instructions[open]')
                dialog.get_by_role('button',name='Next',exact=True).click()
                dialog.locator('input[name="exam-instructions-mode"][value="'+mode+'"]').check()
                for label,value in [('Questions','100'),('Time limit','60 min'),('Maximum marks','100'),('Correct answer','+1'),('Incorrect answer','−0.25')]:
                    fact=dialog.locator('.exam-instructions-facts > div').filter(has=page.get_by_text(label,exact=True))
                    expect(fact.locator('dd')).to_have_text(value)
                expect(dialog.locator('a[href*="Notice_of_adv_CAPF_2026.pdf"]')).to_have_count(1)
                expect(dialog).to_contain_text('English-only, standard-time practice')
                dialog.get_by_role('checkbox',name='I have read and understood the instructions.').check()
                dialog.get_by_role('button',name='I am ready to begin',exact=True).click()
                expect(page.locator('.ssc-mock-exam')).to_have_attribute('data-ssc-mode',mode,timeout=30000)
                expect(page.locator('.exam-rank-notice')).to_have_count(0)
            def select(index,correct):
                active=page.locator('.ssc-mock-exam')
                if int(active.get_attribute('data-ssc-question-index'))!=index:
                    detail=active.locator('.exam-simulator-palette-disclosure')
                    if detail.count() and detail.get_attribute('open') is None:
                        detail.locator('summary').click()
                    active.locator(f'[data-question-index="{index}"]').click()
                expect(active).to_have_attribute('data-ssc-question-index',str(index))
                q=rows[mock['questionIds'][index]]
                expect(active.locator('.ssc-mock-stem')).to_have_text(q['text'])
                active.locator('input[name=ssc-mock-choice]').nth(q['answer'] if correct else (q['answer']+1)%4).check()
            def locked(index):
                loc=page.locator(f'.ssc-mock-exam [data-question-index="{index}"]')
                if loc.count():
                    expect(loc).to_be_disabled()
            def jump(timestamp):
                page.clock.fast_forward(max(0,int(timestamp-page.evaluate('Date.now()'))+1100))
            begin('strict')
            start=attempts()[0]['startedAt']
            expect(page.locator('#ssc-mock-section-timer')).to_be_visible()
            expect(page.get_by_role('button',name='Pause Timer',exact=True)).to_have_count(0)
            for i in range(4):
                if i:
                    jump(start+i*15*60000)
                expect(page.locator('.ssc-mock-header-copy')).to_contain_text(f'Section {i+1} of 4',timeout=10000)
                first=25*i
                if first:
                    locked(first-1)
                if i<3:
                    locked(first+25)
                select(first,True);select(first+1,False)
            jump(start+60*60000)
            acknowledge_mock_completion(page,'#ssc-mock-result')
            result=page.locator('#ssc-mock-result')
            expect(result).to_have_attribute('data-score','3',timeout=30000)
            expect(result).to_have_attribute('data-right','4')
            expect(result).to_have_attribute('data-wrong','4')
            expect(result).to_have_attribute('data-blank','92')
            strict=attempts()[0]
            assert strict['result']['elapsedMs']==60*60000 and [x['score'] for x in strict['result']['sections']]==[.75,.75,.75,.75]
            assert strict['profileSnapshot']['subjects']==['reasoning','general-awareness','quant','english']
            assert strict['profileSnapshot']['qualifying']==[] and strict['profileSnapshot']['penalty']==.25
            page.reload(wait_until='domcontentloaded')
            expect(result).to_have_attribute('data-score','3',timeout=30000)
            assert attempts()==[strict]
            page.goto(series_url,wait_until='domcontentloaded')
            begin('flexible')
            expect(page.locator('#ssc-mock-section-timer:visible')).to_have_count(0)
            select(99,True);select(0,False)
            page.get_by_role('button',name='Pause Timer',exact=True).click()
            paused=next(a for a in attempts() if a['mode']=='flexible')
            page.clock.fast_forward(60000)
            assert next(a for a in attempts() if a['mode']=='flexible')['elapsedMs']==paused['elapsedMs']
            page.get_by_role('button',name='Resume Timer',exact=True).click()
            submit_full_mock(page,cancel_first=True)
            expect(result).to_have_attribute('data-score','0.75',timeout=30000)
            expect(result).to_have_attribute('data-blank','98')
            prior=attempts()
            page.goto(series_url,wait_until='domcontentloaded')
            begin('strict')
            blank=next(a for a in attempts() if a['id'] not in {x['id'] for x in prior})
            jump(blank['startedAt']+60*60000)
            acknowledge_mock_completion(page,'#ssc-mock-result')
            expect(result).to_have_attribute('data-score','0',timeout=30000)
            expect(result).to_have_attribute('data-blank','100')
            assert all(next(a for a in attempts() if a['id']==old['id'])==old for old in prior)
            assert page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")==nursing
            no_overflow(page)
            print(f'CPO real scalar profile all four boundaries, expiry, mixed answers and flexible pause {width}x{height} passed.',flush=True)


def verify_cgl_m08_mock(browser):
    """Actual published Mock 08 start and immutable result, separately on desktop and phone."""
    data=json.loads((site/'ssc-catalog.json').read_bytes())
    mock=next(m for m in data['mocks'] if m['id']=='cgl-2026-tier1-mock-08')
    rows={q['id']:q for q in data['questions']}
    attempt_key='sarkaripe-exam:ssc:attempts:v1'
    for width,height in [(1440,900),(390,844)]:
        with browser.new_context(viewport={'width':width,'height':height},is_mobile=width<600,has_touch=width<600,reduced_motion='reduce',service_workers='block') as context:
            page=context.new_page()
            from datetime import datetime, timezone
            page.clock.set_fixed_time(datetime(2027,1,6,5,29,59,tzinfo=timezone.utc))
            page.goto(base+'exams.html?exam=ssc&mocks=1&series=cgl-2026-tier1&mock='+mock['id'],wait_until='domcontentloaded')
            expect(page.get_by_role('button',name='Open Mock Test',exact=True)).to_be_disabled(timeout=30000)
            expect(page.locator('.practice-window-status')).to_have_text('Locked')
            assert page.evaluate('k=>localStorage.getItem(k)',attempt_key) is None
            page.clock.set_fixed_time(datetime(2027,1,6,5,30,tzinfo=timezone.utc))
            expect(page.get_by_role('button',name='Open Mock Test',exact=True)).to_be_enabled(timeout=10000)
            page.goto(base+'exams.html?exam=ssc&mocks=1&series=cgl-2026-tier1',wait_until='domcontentloaded')
            card=page.locator('[data-ssc-mock="cgl-2026-tier1-mock-08"]')
            expect(card).to_be_visible(timeout=30000)
            expect(card).to_contain_text(expected_ssc_mock_title(mock))
            expect(page.locator('.exam-rank-notice')).to_be_visible()
            page.evaluate("""()=>localStorage.setItem('nursing-marks-v1','[]')""")
            nursing=page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")
            card.get_by_text('Open Mock Test',exact=True).click()
            page.get_by_role('button',name='Open Mock Test',exact=True).click()
            dialog=page.locator('dialog.exam-instructions[open]')
            dialog.get_by_role('button',name='Next',exact=True).click()
            expect(dialog.locator('input[name="exam-instructions-mode"][value="strict"]')).to_be_checked()
            dialog.get_by_role('checkbox',name='I have read and understood the instructions.').check()
            dialog.get_by_role('button',name='I am ready to begin',exact=True).click()
            active=page.locator('.ssc-mock-exam')
            expect(active).to_have_attribute('data-ssc-mode','strict',timeout=30000)
            expect(page.locator('.exam-rank-notice')).to_have_count(0)
            initial=page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')[0]",attempt_key)
            active_url=page.url
            page.clock.set_fixed_time(datetime(2026,12,31,5,30,tzinfo=timezone.utc))
            page.goto(active_url,wait_until='domcontentloaded')
            expect(active).to_be_visible(timeout=30000)
            assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')[0].id",attempt_key)==initial['id']
            for index,correct in [(0,True),(1,False)]:
                q=rows[mock['questionIds'][index]]
                expect(active.locator('.ssc-mock-stem')).to_have_text(q['text'])
                for j,opt in enumerate(q['options']):
                    expect(active.locator('.ssc-option-text').nth(j)).to_have_text('ABCD'[j]+'. '+opt)
                active.locator('input[name=ssc-mock-choice]').nth(q['answer'] if correct else (q['answer']+1)%4).check()
                if index==0: page.get_by_role('button',name='Next Question',exact=True).click()
            submit_full_mock(page,cancel_first=True)
            result=page.locator('#ssc-mock-result')
            expect(result).to_have_attribute('data-score','1.5',timeout=30000)
            expect(result).to_have_attribute('data-right','1')
            expect(result).to_have_attribute('data-wrong','1')
            expect(result).to_have_attribute('data-blank','98')
            verify_result_share(page,'Score: 1.5 / 200','Strict simulation',native=width>600)
            saved=page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
            assert len(saved)==1 and saved[0]['mockId']==mock['id'] and [q['id'] for q in saved[0]['questionOrder']]==mock['questionIds']
            page.reload(wait_until='domcontentloaded')
            expect(result).to_have_attribute('data-score','1.5',timeout=30000)
            assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)==saved
            assert page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")==nursing
            page.goto(base+'exams.html?exam=ssc&mocks=1&series=cgl-2026-tier1',wait_until='domcontentloaded')
            expect(card.locator('.practice-window-status')).to_have_text('Locked')
            expect(card.get_by_role('link',name='Open Mock Test')).to_have_count(0)
            review=page.locator('[data-ssc-attempt="'+saved[0]['id']+'"]').get_by_role('link',name='View result')
            expect(review).to_be_visible()
            review.click()
            expect(result).to_have_attribute('data-score','1.5',timeout=30000)
            assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)==saved
            page.clock.set_fixed_time(datetime(2027,1,8,5,30,tzinfo=timezone.utc))
            page.goto(base+'exams.html?exam=ssc&mocks=1&series=cgl-2026-tier1',wait_until='domcontentloaded')
            expect(card.locator('.practice-window')).to_have_attribute('data-practice-phase','past')
            expect(card.get_by_role('link',name='Open Mock Test')).to_be_visible()
            # Exact ordinary allocation remains 01–08 past, 09 live, 10–12 upcoming;
            # the separately tested New Year paper never changes regular counts.
            ordinary='[data-ssc-mock]:not([data-ssc-mock="cgl-2026-tier1-mock-14"])'
            expect(page.locator('[data-schedule-section=past] '+ordinary)).to_have_count(8)
            expect(page.locator('[data-schedule-section=live] '+ordinary)).to_have_count(1)
            expect(page.locator('[data-schedule-section=upcoming] '+ordinary)).to_have_count(3)
            assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)==saved
            no_overflow(page)
            print(f'CGL M08 requeued lock, active resume, exact options, scoring and saved result {width}x{height} passed.',flush=True)


def verify_canonical_chapter_pyq(browser):
    # A single canonical collection renders all verified chapter questions,
    # original notes and bank completion. Merely visiting does not write study data.
    for width in (1440,390,320):
        with browser.new_context(viewport={"width":width,"height":900},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce") as ctx:
            page=ctx.new_page()
            page.goto(base+"nursing/anatomy-and-physiology/",wait_until="domcontentloaded")
            target=page.evaluate("""()=>new URL(SarkariPeStudyRoutes.nativeHref('Chapters/Anatomy-and-Physiology/Previous-Year-Questions/'),document.baseURI).href""")
            assert ".md" not in target and "doc=" not in target
            before=page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")
            page.goto(target,wait_until="domcontentloaded")
            root=page.locator("#unified-pyq.progress-pyq-reader")
            expect(root.locator(".unified-pyq-card[data-mode=interactive]").first).to_be_visible(timeout=30000)
            expected=page.evaluate("""()=>{const rows=progressCatalog.filter(r=>r.chapter==='Anatomy-and-Physiology'&&r.kind==='pyq');return {slots:rows.reduce((s,r)=>s+r.slots,0),scoreable:rows.reduce((s,r)=>s+r.scoreable,0),paths:rows.map(r=>r.path).sort()}}""")
            expect(root).to_have_attribute("data-source-slots",str(expected["slots"]))
            expect(root).to_have_attribute("data-interactive",str(expected["scoreable"]))
            expect(root.locator('[data-pyq-count=reading] strong')).to_have_text(str(expected["slots"]-expected["scoreable"]))
            expect(root.locator(".progress-pyq-notes")).not_to_have_attribute("open","")
            expect(root.locator(".unified-pyq-resources")).not_to_have_attribute("open","")
            for _ in range((max(0,expected["scoreable"]-12)+11)//12):root.locator(".unified-pyq-more").click()
            expect(root.locator(".unified-pyq-list .unified-pyq-card[data-mode=interactive]")).to_have_count(expected["scoreable"])
            assert root.locator(".unified-pyq-list .unified-pyq-source-link").evaluate_all("els=>els.every(a=>!a.href.includes('.md')&&!a.href.includes('doc='))")
            root.locator(".unified-pyq-resources > summary").click()
            assert sorted(root.locator("input[data-progress-path]").evaluate_all("els=>els.map(e=>e.dataset.progressPath)"))==expected["paths"]
            root.locator(".progress-pyq-notes > summary").click()
            expect(root.locator(".progress-pyq-note-list .unified-pyq-check")).to_have_count(0)
            no_overflow(page)
            readback=page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")
            navigation={"nursing-last","nursing-recent-v1"}
            assert readback.get("nursing-last")=="Chapters/Anatomy-and-Physiology/Previous-Year-Questions/"
            assert {k:v for k,v in before.items() if k not in navigation}=={k:v for k,v in readback.items() if k not in navigation}
            if width!=390:continue
            # The validated legacy filter names retain their meaning on the sole canonical leaf.
            page.goto(base+"nursing-progress/previous-year/?chapter=Anatomy-and-Physiology&q=Anatomy&status=not-started",wait_until="domcontentloaded")
            page.wait_for_url(target+"?q=Anatomy&status=not-started")
            expect(root.locator(".unified-pyq-summary")).to_be_visible(timeout=30000)
            root.get_by_role("button",name="Show question filters").click()
            expect(root.get_by_role("searchbox",name="Search previous year questions")).to_have_value("Anatomy")
            expect(root.get_by_label("Bank completion",exact=True)).to_have_value("not-started")
            source_query=page.evaluate("""()=>{const r=progressCatalog.find(r=>r.chapter==='Anatomy-and-Physiology'&&r.kind==='pyq'&&r.scoreable>0);return {term:r.path.split('/').at(-1).replace(/\\.md$/,''),path:r.path,scoreable:r.scoreable}}""")
            page.goto(base+"?"+urlencode({"progress":"1","kind":"pyq","chapter":"Anatomy-and-Physiology","q":source_query["term"]}),wait_until="domcontentloaded")
            expect(root.locator(".unified-pyq-card[data-mode=interactive]").first).to_be_visible(timeout=30000)
            assert urlsplit(page.url).path==urlsplit(target).path and ".md" not in page.url
            assert root.locator(".unified-pyq-card[data-mode=interactive]").evaluate_all("els=>els.every(e=>e.dataset.sourcePath.endsWith('/'+new URLSearchParams(location.search).get('q')+'.md'))")
            page.goto(target,wait_until="domcontentloaded")
            card=root.locator(".unified-pyq-list .unified-pyq-card[data-mode=interactive]").first
            expect(card).to_be_visible(timeout=30000)
            path,key=card.get_attribute("data-source-path"),card.get_attribute("data-question-key")
            expected_answer=page.evaluate("""async([path,key])=>{const metrics=await getMetrics(),record=metrics.chapters.flatMap(c=>c.records).find(r=>r.path===path),rows=await loadPyqSourceItems(record),row=rows.find(r=>r.mode==='interactive'&&practiceKey(r.q)===key);return row.q.key}""",[path,key])
            card.locator('input[value="'+expected_answer+'"]').check()
            card.get_by_role("button",name="Check answer").click()
            expect(card.locator(".unified-pyq-feedback")).to_contain_text("Correct!")
            assert page.evaluate("""([path,key])=>{const banks=loadRoutine().banks;return Object.keys(banks).length===1&&banks[path]?.questions?.[key]?.right===true}""",[path,key])
            card.get_by_role("button",name="Bookmark",exact=True).click()
            root.locator(".unified-pyq-resources > summary").click()
            note=page.evaluate("""()=>progressCatalog.find(r=>r.chapter==='Anatomy-and-Physiology'&&r.kind==='pyq'&&r.scoreable===0)?.path""")
            assert note
            row=root.locator(".progress-pyq-source-row").filter(has=page.locator("input[data-progress-path="+json.dumps(note)+"]"))
            checkbox=row.locator("input[data-progress-path]")
            checkbox.check()
            root.get_by_role("button",name="Show question filters").click()
            root.get_by_label("Bank completion",exact=True).select_option("done")
            expect(row).to_be_visible()
            checkbox.uncheck()
            expect(row).to_be_hidden(timeout=10000)
            root.get_by_label("Bank completion",exact=True).select_option("all")
            expect(row).to_be_visible()
            preserved=page.evaluate("""()=>{const routine=loadRoutine();delete routine.banks;return {routine,other:Object.fromEntries(Object.entries(localStorage).filter(([k])=>!['nursing-routine-v1','nursing-completion-v1'].includes(k)))}}""")
            reset=root.get_by_role("button",name="Reset all PYQ progress in this chapter")
            page.once("dialog",lambda dialog:dialog.dismiss())
            reset.click()
            assert page.evaluate("""([path,key])=>loadRoutine().banks[path]?.questions?.[key]?.right===true""",[path,key])
            exact_card=root.locator(".unified-pyq-list .unified-pyq-card[data-question-key="+json.dumps(key)+"]").first
            expect(exact_card.get_by_role("button",name="Check answer")).to_be_disabled()
            page.once("dialog",lambda dialog:dialog.accept())
            reset.click()
            expect(exact_card).to_have_attribute("data-previously-checked","false",timeout=30000)
            expect(exact_card.locator('input[value="'+expected_answer+'"]')).to_be_enabled()
            expect(exact_card.get_by_role("button",name="Remove bookmark",exact=True)).to_be_visible()
            assert page.evaluate("""([path,key])=>!loadRoutine().banks[path]?.questions?.[key]""",[path,key])
            assert page.evaluate("""()=>{const routine=loadRoutine();delete routine.banks;return {routine,other:Object.fromEntries(Object.entries(localStorage).filter(([k])=>!['nursing-routine-v1','nursing-completion-v1'].includes(k)))}}""")==preserved
            assert page.url==target
            no_overflow(page)


def verify_progress_filter_loading(browser):
    metrics=json.loads((site/'study-metrics.json').read_bytes())
    nursing_chapters=metrics['chapters']
    nursing_count=len(nursing_chapters)
    anatomy=next(c for c in nursing_chapters if c['id']=='Anatomy-and-Physiology')
    anatomy_name=anatomy['name']
    anatomy_mocks=sum(r.get('category')=='mock' and '/Mock-Tests/' in r['path'] and r.get('slots',0)>0 and metrics['resources'][r['path']].get('type')=='Mock test' and not metrics['resources'][r['path']].get('draft') and not metrics['resources'][r['path']].get('historical') for r in anatomy['records'])
    ssc_count=sum(bool(c.get('practiceIds')) for c in json.loads((site/'ssc-data/v2/manifest.json').read_bytes())['chapters'])
    for width,height in [(1440,900),(390,844),(320,844)]:
        with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce") as ctx:
            page=ctx.new_page()
            # Native private progress dashboard and focused routes reuse browser-local state.
            page.goto(base+"nursing-progress/",wait_until="domcontentloaded")
            expect(page.locator(".progress-chapter-entry")).to_have_count(nursing_count,timeout=30000)
            expect(page.locator(".completion-chapter")).to_have_count(0)
            expect(page.locator('.progress-chapter-entry[data-progress-chapter="Anatomy-and-Physiology"] [data-progress-count=mock] strong')).to_have_text(str(anatomy_mocks))
            expect(page.locator("meta[name=robots]")).to_have_attribute("content","noindex, follow")
            before_dashboard=page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")
            # One native reader per category: compare the actual Library link
            # to the Progress card before navigating either entrypoint.
            library=ctx.new_page()
            library.goto(base+"nursing/",wait_until="domcontentloaded")
            # The pre-hydration no-JS fallback contains chapter cards too.
            # Wait for the real interactive grouped Library, then inspect its links.
            chapter_group=library.locator("#chapters details.chapter-group").filter(has=library.locator('a.chapter[href="./nursing/anatomy-and-physiology/"]'))
            expect(chapter_group).to_have_count(1,timeout=30000)
            if chapter_group.get_attribute("open") is None: chapter_group.locator(":scope > summary").click()
            chapter_card=chapter_group.locator(".chapter-card").filter(has=library.locator('a.chapter[href="./nursing/anatomy-and-physiology/"]'))
            expect(chapter_card).to_be_visible(timeout=30000)
            for kind,folder in (("mock","Mock-Tests"),("mcq","MCQs"),("pyq","Previous-Year-Questions")):
                page.locator('.progress-chapter-entry[data-progress-chapter="Anatomy-and-Physiology"]').click()
                assert "/nursing-progress/chapters/anatomy-and-physiology/" in page.url and "chapter=" not in page.url
                expect(page.locator(".progress-focus-card")).to_have_count(3,timeout=30000)
                expect(page.locator(".progress-heading h1")).to_have_text(anatomy_name)
                target=chapter_card.locator(f'[data-study-section="{folder}"]').get_attribute("href")
                action=page.locator(f'.progress-focus-card[data-progress-focus="{kind}"]')
                expect(action).to_have_attribute("href",target)
                action.click()
                expect(page.locator("#reader")).to_be_visible(timeout=30000)
                expect(page.locator("#reader")).to_have_attribute("data-surface","folder")
                assert "/nursing/anatomy-and-physiology/study/" in page.url and ".md" not in page.url and "doc=" not in page.url
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
                assert page.evaluate("()=>SarkariPeStudyRoutes.nativeSourceFromDocument(new URL(location.href),document)")=="Chapters/Anatomy-and-Physiology/"+folder+"/"
                page.wait_for_function("p=>localStorage.getItem('nursing-last')===p",arg="Chapters/Anatomy-and-Physiology/"+folder+"/")
                if kind=="mock":
                    # Follow the same concrete bank from the two actual
                    # entrypoint links at desktop and both mobile widths.
                    short_href="./nursing/anatomy-and-physiology/mock-tests/mock-01/"
                    bank_source="Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-01-120-v2.md"
                    lib_folder=ctx.new_page()
                    try:
                        lib_folder.goto(base+target.removeprefix("./"),wait_until="domcontentloaded")
                        for reader_page in (page,lib_folder):
                            expect(reader_page.locator("#reader")).to_have_attribute("data-surface","folder",timeout=30000)
                            bank=reader_page.locator('a[href="'+short_href+'"]:visible').first
                            expect(bank).to_be_visible(timeout=30000)
                            bank.click()
                            expect(reader_page.locator(".practice-start-actions button").first).to_be_visible(timeout=30000)
                            assert reader_page.url.endswith(short_href[1:])
                            assert reader_page.evaluate("()=>SarkariPeStudyRoutes.nativeSourceFromDocument(new URL(location.href),document)")==bank_source
                            no_overflow(reader_page)
                        assert page.url==lib_folder.url
                        expect(page.locator("#reader-title")).to_have_text(lib_folder.locator("#reader-title").inner_text())
                    finally:
                        lib_folder.close()
                    page.go_back(wait_until="domcontentloaded")
                    expect(page.locator("#reader")).to_have_attribute("data-surface","folder",timeout=30000)
                page.go_back(wait_until="domcontentloaded")
                expect(page.locator(".progress-focus-card")).to_have_count(3,timeout=30000)
                assert "/nursing-progress/chapters/anatomy-and-physiology/" in page.url
                page.locator(".progress-dashboard-back").click()
                expect(page.locator(".progress-chapter-entry")).to_have_count(nursing_count,timeout=30000)
            # Concept and video entrypoints share the exact Library destinations.
            foundation_name=next(c['name'] for c in nursing_chapters if c['id']=='Nursing-Foundations')
            foundations=library.locator("#chapters details.chapter-group .chapter-card").filter(has=library.locator('a.chapter[href="./nursing/nursing-foundations/"]'))
            page.locator('.progress-chapter-entry[data-progress-chapter="Nursing-Foundations"]').click()
            expect(page.locator(".progress-heading h1")).to_have_text(foundation_name,timeout=30000)
            for label,section in (("Theory →","Concepts"),("Videos →","videos")):
                expect(page.get_by_role("link",name=label,exact=True)).to_have_attribute("href",foundations.locator(f'[data-study-section="{section}"]').get_attribute("href"))
            page.locator(".progress-dashboard-back").click()
            expect(page.locator(".progress-chapter-entry")).to_have_count(nursing_count,timeout=30000)
            # Filtered chapter cards preserve supported q/status. Unsupported
            # filters remain explicit analytics rather than dropping the query.
            page.goto(base+"nursing-progress/previous-year/?q=Anatomy&status=not-started",wait_until="domcontentloaded")
            pyq_card=page.locator('.progress-chapter-card[data-progress-chapter="Anatomy-and-Physiology"]')
            expect(pyq_card).to_be_visible(timeout=30000)
            assert "q=Anatomy" in pyq_card.get_attribute("href") and "status=not-started" in pyq_card.get_attribute("href")
            pyq_card.click()
            expect(page.locator("#unified-pyq")).to_be_visible(timeout=30000)
            assert "q=Anatomy" in page.url and "status=not-started" in page.url
            page.goto(base+"nursing-progress/practice/?q=Anatomy",wait_until="domcontentloaded")
            analytics=page.locator('.progress-chapter-card[data-progress-chapter="Anatomy-and-Physiology"]')
            expect(analytics).to_contain_text("View filtered progress",timeout=30000)
            analytics.click()
            expect(page.locator(".progress-filter-transfer")).to_contain_text("These filters stay in My Progress",timeout=30000)
            assert "q=Anatomy" in page.url and "/nursing-progress/practice/" in page.url
            expect(page.get_by_role("link",name="Open all chapter resources →")).to_have_attribute("href",chapter_card.locator('[data-study-section="MCQs"]').get_attribute("href"))
            page.goto(base+"?progress=1&kind=pyq&kind=mcq&chapter=Anatomy-and-Physiology",wait_until="domcontentloaded")
            expect(page.locator(".progress-filter-transfer")).to_contain_text("ambiguous filters",timeout=30000)
            expect(page.locator("#reader")).to_be_hidden()
            library.close()
            after_dashboard=page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")
            navigation_keys={"nursing-last","nursing-recent-v1"}
            assert {k:v for k,v in before_dashboard.items() if k not in navigation_keys}=={k:v for k,v in after_dashboard.items() if k not in navigation_keys}, "Opening a canonical resource may remember only the normal study navigation, not learner progress"
            from datetime import datetime, timezone
            page.clock.set_fixed_time(datetime(2026,12,31,5,30,tzinfo=timezone.utc))
            page.goto(base+"ssc-progress/",wait_until="domcontentloaded")
            expect(page.locator(".progress-chapter-entry")).to_have_count(ssc_count,timeout=30000)
            expect(page.locator("meta[name=robots]")).to_have_attribute("content","noindex, follow")
            before_ssc=page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")
            page.locator(".progress-chapter-entry").first.click()
            assert "/ssc-progress/chapters/" in page.url and "chapter=" not in page.url
            expect(page.locator(".progress-focus-card")).to_have_count(3,timeout=30000)
            for unavailable in ("mock","pyq"):
                expect(page.locator(f".progress-focus-card[data-progress-focus={unavailable}]")).to_contain_text("Not available yet")
                expect(page.locator(f"a.progress-focus-card[data-progress-focus={unavailable}]")).to_have_count(0)
            page.locator(".progress-dashboard-back").click()
            expect(page.locator(".progress-chapter-entry")).to_have_count(ssc_count,timeout=30000)
            for kind,slug in (("mock","mocks"),("mcq","practice")):
                if kind=="mock":
                    page.get_by_role("link",name=re.compile("Full mock progress")).click()
                else:
                    page.locator(".progress-chapter-entry").first.click()
                    page.locator('.progress-focus-card[data-progress-focus="mcq"]').click()
                if kind=="mcq":
                    expect(page.locator("#ssc-question-reader")).to_be_visible(timeout=30000)
                    assert "/ssc/chapters/" in page.url and "chapter=" not in page.url
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
                    page.go_back(wait_until="domcontentloaded")
                    expect(page.locator(".progress-focus-card")).to_have_count(3,timeout=30000)
                    page.locator(".progress-dashboard-back").click()
                    expect(page.locator(".progress-chapter-entry")).to_have_count(ssc_count,timeout=30000)
                    continue
                expect(page.locator(".progress-chapter-card").first).to_be_visible(timeout=30000)
                assert "/ssc-progress/"+slug+"/" in page.url
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")
                if kind=="mock":
                    upcoming=page.locator('[data-progress-mock="cgl-2026-tier1-mock-06"]')
                    expect(upcoming.locator(".practice-window")).to_have_attribute("data-practice-phase","upcoming")
                    expect(upcoming.locator(".practice-window")).to_contain_text("Starts in 2d")
                    expect(upcoming.locator(".progress-focus-cta")).to_have_text("View release status →")
                    expect(upcoming.locator(".practice-window-status")).to_have_text("Locked")
                    expect(upcoming.locator(".practice-lock-icon")).to_be_visible()
                    expect(upcoming.locator(".practice-window-lock:visible")).to_have_count(0)
                    assert before_ssc==page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))"), "Progress view itself must not write storage"
                    upcoming.click()
                    start=page.get_by_role("button",name="Open Mock Test",exact=True)
                    expect(start).to_be_disabled(timeout=30000)
                    # Native paper route selects SSC without mutating the saved family preference.
                    # No learner data, attempt, timing, or preference key may change.
                    assert urlsplit(page.url).path=="/ssc/mock-tests/cgl-2026-tier1-mock-06/"
                    assert before_ssc==page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))"), "Locked native mock changed browser storage"
                    page.go_back(wait_until="domcontentloaded")
                    expect(upcoming.locator(".progress-focus-cta")).to_have_text("View release status →")
                    page.clock.set_fixed_time(datetime(2027,1,2,5,30,tzinfo=timezone.utc))
                    expect(upcoming.locator(".practice-window")).to_have_attribute("data-practice-phase","live",timeout=10000)
                    expect(upcoming.locator(".progress-focus-cta")).to_have_text("Open mock →")
                    expect(upcoming.locator(".practice-window-status")).to_have_text("LIVE")
                    expect(upcoming.locator(".practice-lock-icon")).to_have_count(0)
                    expect(upcoming.locator(".practice-window-lock:visible")).to_have_count(0)
                if kind=="mcq":
                    assert "chapter=" in page.url
                    expect(page.locator(".progress-chapter-card progress")).to_have_count(0)
                    expect(page.locator(".progress-chapter-card").first).to_contain_text("reviewed practice questions")
                page.locator(".progress-dashboard-back").click()
                if kind=="mcq":
                    expect(page.locator(".progress-focus-card")).to_have_count(3,timeout=30000)
                    page.locator(".progress-dashboard-back").click()
                expect(page.locator(".progress-chapter-entry")).to_have_count(ssc_count,timeout=30000)
            assert before_ssc==page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))"), "SSC progress navigation must not write learner storage"
            chapter_id=page.locator(".progress-chapter-entry").first.get_attribute("data-progress-chapter")
            page.goto(base+"exams.html?"+urlencode({"exam":"ssc","progress":"1","kind":"mcq","chapter":chapter_id}),wait_until="domcontentloaded")
            expect(page.locator("#ssc-question-reader")).to_be_visible(timeout=30000)
            assert urlsplit(page.url).path=="/ssc/chapters/"+chapter_id+"/"
            expected_legacy=dict(before_ssc);expected_legacy["sarkaripe-exam-v1"]="ssc"
            assert page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")==expected_legacy
            page.goto(base+"exams.html?"+urlencode({"exam":"ssc","progress":"1","kind":"mcq","chapter":chapter_id,"q":"history"}),wait_until="domcontentloaded")
            expect(page.get_by_role("link",name="Open all chapter practice →")).to_have_attribute("href","./ssc/chapters/"+chapter_id+"/",timeout=30000)
            assert "q=history" in page.url
            expect(page.locator("#ssc-question-reader")).to_have_count(0)
            assert page.evaluate("()=>Object.fromEntries(Object.entries(localStorage))")==expected_legacy

    # Hold the inventory fetch explicitly. No timing/sleep assumptions or shared learner state.
    gate = """(() => {
      const original=window.fetch.bind(window);
      let release;
      const hold=new Promise(resolve=>release=resolve);
      window.__releaseProgressMetrics=()=>release();
      window.fetch=(input,init)=>{
        const path=new URL(typeof input==='string'?input:input.url||String(input),location.href).pathname;
        if(path.endsWith('/study-metrics.json')){
          window.__progressMetricsHeld=true;
          return hold.then(()=>original(input,init));
        }
        return original(input,init);
      };
    })()"""
    sample="Chapters/Respiratory-System/MCQs/Day-01-Complete-Respiratory-Anatomy-Physiology.md"
    for width,height in [(1440,900),(390,844)]:
        with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce") as ctx:
            ctx.add_init_script(gate)
            page=ctx.new_page()
            page.goto(base+"?progress=1&chapter=Respiratory-System",wait_until="domcontentloaded")
            page.wait_for_function("window.__progressMetricsHeld===true")
            expect(page.locator("#progress-page")).to_be_attached()
            expect(page.locator("#progress-page")).to_be_hidden()
            expect(page.locator("#workspace-startup .workspace-startup-indicator")).to_be_visible()
            expect(page.locator("#progress-list")).to_have_attribute("aria-busy","true")
            expect(page.locator("#progress-status")).to_have_text("Loading study checklist…")
            for control in ("#progress-filter-toggle","#progress-chapter","#progress-kind","#progress-search","#progress-filter","#clear-progress","#reset-progress"):
                expect(page.locator(control)).to_be_disabled()
            # A disabled native click cannot open the panel or drop a user selection during boot.
            page.locator("#progress-filter-toggle").evaluate("(e)=>e.click()")
            expect(page.locator("#progress-filter-toggle")).to_have_attribute("aria-expanded","false")
            expect(page.locator("#progress-filter-panel")).not_to_have_attribute("open","")
            page.evaluate("window.__releaseProgressMetrics()")
            expect(page.locator("#progress-list")).to_have_attribute("aria-busy","false",timeout=30000)
            expect(page.locator("#progress-filter-toggle")).to_be_enabled()
            expect(page.locator("#progress-chapter")).to_have_value("Respiratory-System")
            expect(page.locator(".completion-chapter")).to_have_count(1)
            # A single genuine checked resource in this isolated test context.
            expand_folders(page,"progress","mcq")
            bank=page.locator(".completion-resource input[data-progress-path="+json.dumps(sample)+"]")
            expect(bank).to_be_visible()
            bank.check()
            expect(bank).to_be_checked()
            page.locator("#progress-filter-toggle").click()
            page.locator("#progress-filter").select_option("done")
            expect(page.locator("#progress-filter")).to_have_value("done")
            expand_folders(page,"progress","mcq")
            expect(page.locator("#progress-filter")).to_have_value("done")
            expect(page.locator(".completion-resource")).to_have_count(1)
            expect(page.locator(".completion-resource input[data-progress-path]")).to_have_attribute("data-progress-path",sample)
            no_overflow(page)
            # URL-backed video filters share initialization; preserve their requested state.
            page.goto(base+"?progress=1&chapter=Respiratory-System&kind=videos&videoStatus=pending",wait_until="domcontentloaded")
            page.wait_for_function("window.__progressMetricsHeld===true")
            expect(page.locator("#progress-filter")).to_be_disabled()
            page.evaluate("window.__releaseProgressMetrics()")
            page.wait_for_url("**/nursing/respiratory-system/?videoStatus=pending#chapter-videos")
            page.wait_for_function("window.__progressMetricsHeld===true")
            page.evaluate("window.__releaseProgressMetrics()")
            expect(page.locator("#chapter-videos")).to_be_visible(timeout=30000)
            assert urlsplit(page.url).query=="videoStatus=pending"
            no_overflow(page)
            # Failed inventory must leave controls inert and reveal a truthful status.
            page.route("**/study-metrics.json*",lambda route:route.abort())
            page.goto(base+"?progress=1&chapter=Respiratory-System",wait_until="domcontentloaded")
            page.wait_for_function("window.__progressMetricsHeld===true")
            page.evaluate("window.__releaseProgressMetrics()")
            expect(page.locator("#progress-list")).to_have_attribute("aria-busy","false",timeout=30000)
            expect(page.locator("#progress-status")).to_have_text("Study inventory unavailable. Your saved progress is unchanged.")
            expect(page.locator("#progress-filter-toggle")).to_be_disabled()
            expect(page.locator("#reset-progress")).to_be_disabled()
            expect(page.locator(".completion-resource")).to_have_count(0)
    print("Progress loading gate: delayed and failed inventory, disabled early controls, exact completed filter and video URL state passed at 1440/390.",flush=True)


def verify_chsl_m04_mock(browser):
    """Actual published CHSL Mock 04 start and immutable result, separately on desktop and phone."""
    data=json.loads((site/'ssc-catalog.json').read_bytes())
    mock=next(m for m in data['mocks'] if m['id']=='chsl-2026-tier1-mock-04')
    rows={q['id']:q for q in data['questions']}
    attempt_key='sarkaripe-exam:ssc:attempts:v1'
    for width,height in [(1440,900),(390,844)]:
        with browser.new_context(viewport={'width':width,'height':height},is_mobile=width<600,has_touch=width<600,reduced_motion='reduce',service_workers='block') as context:
            page=context.new_page()
            page.goto(base+'exams.html?exam=ssc&mocks=1&series=chsl-2026-tier1',wait_until='domcontentloaded')
            card=page.locator('[data-ssc-mock="chsl-2026-tier1-mock-04"]')
            expect(card).to_be_visible(timeout=30000)
            expect(card).to_contain_text(expected_ssc_mock_title(mock))
            expect(page.locator('.exam-rank-notice')).to_be_visible()
            page.evaluate("""()=>localStorage.setItem('nursing-marks-v1','[]')""")
            nursing=page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")
            card.get_by_text('Open Mock Test',exact=True).click()
            page.get_by_role('button',name='Open Mock Test',exact=True).click()
            dialog=page.locator('dialog.exam-instructions[open]')
            dialog.get_by_role('button',name='Next',exact=True).click()
            expect(dialog.locator('input[name="exam-instructions-mode"][value="strict"]')).to_be_checked()
            dialog.get_by_role('checkbox',name='I have read and understood the instructions.').check()
            dialog.get_by_role('button',name='I am ready to begin',exact=True).click()
            active=page.locator('.ssc-mock-exam')
            expect(active).to_have_attribute('data-ssc-mode','strict',timeout=30000)
            expect(page.locator('.exam-rank-notice')).to_have_count(0)
            for index,correct in [(0,True),(1,False)]:
                q=rows[mock['questionIds'][index]]
                expect(active.locator('.ssc-mock-stem')).to_have_text(q['text'])
                for j,opt in enumerate(q['options']):
                    expect(active.locator('.ssc-option-text').nth(j)).to_have_text('ABCD'[j]+'. '+opt)
                active.locator('input[name=ssc-mock-choice]').nth(q['answer'] if correct else (q['answer']+1)%4).check()
                if index==0: page.get_by_role('button',name='Next Question',exact=True).click()
            submit_full_mock(page,cancel_first=True)
            result=page.locator('#ssc-mock-result')
            expect(result).to_have_attribute('data-score','1.5',timeout=30000)
            expect(result).to_have_attribute('data-right','1')
            expect(result).to_have_attribute('data-wrong','1')
            expect(result).to_have_attribute('data-blank','98')
            saved=page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
            assert len(saved)==1 and saved[0]['mockId']==mock['id'] and [q['id'] for q in saved[0]['questionOrder']]==mock['questionIds']
            page.reload(wait_until='domcontentloaded')
            expect(result).to_have_attribute('data-score','1.5',timeout=30000)
            assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)==saved
            assert page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")==nursing
            no_overflow(page)
            print(f'CHSL M04 actual start, exact options, scoring and persisted review {width}x{height} passed.',flush=True)


def verify_held_ssc_mocks(browser):
    """Each newly reviewed paper is reachable, starts from exact shards, scores and reloads on desktop and phone."""
    data=json.loads((site/'ssc-catalog.json').read_bytes())
    rows={q['id']:q for q in data['questions']}
    attempt_key='sarkaripe-exam:ssc:attempts:v1'
    from datetime import datetime, timezone
    with browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block') as context:
        page=context.new_page()
        page.clock.set_fixed_time(datetime(2026,12,31,5,30,tzinfo=timezone.utc))
        # This is an ordinary-calendar regression; the real special is tested separately.
        held_calendar,count=re.subn(r"(?m)^\s*const SPECIAL_RELEASE=(?:null|\{[^\n]*\});\s*$"," const SPECIAL_RELEASE=null;\n",(site/"practice-schedule.js").read_text())
        assert count==1
        context.route(re.compile(r".*/practice-schedule\.js(?:\?.*)?$"),lambda route:route.fulfill(content_type="application/javascript",body=held_calendar))
        special_ids={"cgl-2026-tier1-mock-14","chsl-2026-tier1-mock-08","mts-2025-cbe-new-year-2027","cpo-2026-paper1-new-year-2027"}
        # Other published series keep their existing dates and exact past/open inventory.
        for family,live_numbers,upcoming_numbers,past_numbers in (
            ('chsl-2026-tier1',(5,),(6,7),(1,2,3,4)),
            ('mts-2025-cbe',(3,),(),(1,2)),
            ('cpo-2026-paper1',(),(),(1,))
        ):
            page.goto(base+'exams.html?exam=ssc&mocks=1&series='+family,wait_until='domcontentloaded')
            expect(page.locator('[data-ssc-series="'+family+'"]')).to_be_visible(timeout=30000)
            expected_ids=set()
            for phase,numbers in (('live',live_numbers),('upcoming',upcoming_numbers),('past',past_numbers)):
                cards=page.locator('[data-schedule-section='+phase+'] [data-ssc-mock]')
                ids={family+'-mock-%02d'%n for n in numbers}
                expected_ids.update(ids)
                expect(cards).to_have_count(len(ids))
                assert set(cards.evaluate_all('els=>els.map(e=>e.dataset.sscMock)'))==ids
                expect(cards.get_by_role('link',name='Open Mock Test')).to_have_count(0 if phase=='upcoming' else len(ids))
            assert expected_ids=={m['id'] for m in data['mocks'] if m['profileId']==family and m['id'] not in special_ids}
            assert page.evaluate('k=>localStorage.getItem(k)',attempt_key) is None
        route=base+'exams.html?exam=ssc&mocks=1&series=cgl-2026-tier1'
        page.goto(route,wait_until='domcontentloaded')
        live=page.locator('[data-schedule-section=live] [data-ssc-mock]')
        future=page.locator('[data-schedule-section=upcoming] [data-ssc-mock]')
        expect(live).to_have_attribute('data-ssc-mock','cgl-2026-tier1-mock-05')
        expect(future).to_have_count(7)
        assert future.evaluate_all('els=>els.map(e=>e.dataset.sscMock)')==['cgl-2026-tier1-mock-%02d'%n for n in (6,7,8,9,10,11,12)]
        past=page.locator('[data-schedule-section=past] [data-ssc-mock]')
        expect(past).to_have_count(4)
        assert set(past.evaluate_all('els=>els.map(e=>e.dataset.sscMock)'))=={'cgl-2026-tier1-mock-%02d'%n for n in (1,2,3,4)}
        assert set(page.locator('[data-ssc-mock]').evaluate_all('els=>els.map(e=>e.dataset.sscMock)'))=={m['id'] for m in data['mocks'] if m['profileId']=='cgl-2026-tier1' and m['id'] not in special_ids}
        expect(future.get_by_role('link',name='Open Mock Test')).to_have_count(0)
        expect(live.locator('.practice-window-status')).to_have_text('LIVE')
        expect(live.locator('[data-practice-countdown]')).to_have_text('Ends in 2d 00h 00m 00s')
        expect(future.first.locator('.practice-window-status')).to_have_text('Locked')
        expect(future.first.locator('.practice-lock-icon')).to_be_visible()
        expect(future.first.locator('[data-practice-countdown]')).to_have_text('Starts in 2d 00h 00m 00s')
        expect(future.first.locator('.practice-window-lock')).to_have_count(0)
        expect(page.locator('[data-schedule-section=live] .practice-section-count')).to_have_text('1')
        expect(page.locator('[data-schedule-section=upcoming] .practice-section-count')).to_have_text('7')
        page.evaluate("()=>{window.__sscClockCard=document.querySelector('[data-schedule-section=live] [data-ssc-mock]');window.__sscClockStatus=window.__sscClockCard.querySelector('.practice-window-status')}")
        difficulty=page.get_by_label("Mock difficulty",exact=True)
        difficulty.focus()
        page.clock.set_fixed_time(datetime(2026,12,31,5,30,1,tzinfo=timezone.utc))
        expect(live.locator('[data-practice-countdown]')).to_have_text('Ends in 1d 23h 59m 59s',timeout=5000)
        expect(future.first.locator('[data-practice-countdown]')).to_have_text('Starts in 1d 23h 59m 59s')
        expect(difficulty).to_be_focused()
        assert page.evaluate("()=>window.__sscClockCard===document.querySelector('[data-schedule-section=live] [data-ssc-mock]')&&window.__sscClockStatus===window.__sscClockCard.querySelector('.practice-window-status')")
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
        assert page.evaluate('k=>localStorage.getItem(k)',attempt_key) is None
        page.goto(route+'&mock=cgl-2026-tier1-mock-06',wait_until='domcontentloaded')
        start=page.get_by_role('button',name='Open Mock Test',exact=True)
        expect(start).to_be_disabled(timeout=30000)
        expect(page.locator('.practice-window[data-practice-phase=upcoming]')).to_be_visible()
        expect(page.locator('.practice-lock-icon')).to_be_visible()
        expect(page.locator('.practice-window-status')).to_have_text('Locked')
        expect(page.locator('.practice-window-lock:visible')).to_have_count(0)
        assert page.evaluate('k=>localStorage.getItem(k)',attempt_key) is None
        page.clock.set_fixed_time(datetime(2027,1,2,5,30,tzinfo=timezone.utc))
        expect(start).to_be_enabled(timeout=10000)
        expect(page.locator('.practice-window-status')).to_have_text('LIVE')
        expect(page.locator('.practice-lock-icon')).to_have_count(0)
        start.click()
        dialog=page.locator('dialog.exam-instructions[open]')
        dialog.get_by_role('button',name='Next',exact=True).click()
        dialog.locator('input[name="exam-instructions-mode"][value="strict"]').check()
        dialog.get_by_role('checkbox',name='I have read and understood the instructions.').check()
        # Backdating a device while instructions are open must not create an early attempt.
        page.clock.set_fixed_time(datetime(2026,12,31,5,30,tzinfo=timezone.utc))
        dialog.get_by_role('button',name='I am ready to begin',exact=True).click()
        expect(start).to_be_disabled()
        expect(page.locator('.practice-window[data-practice-phase=upcoming]')).to_be_visible()
        assert page.evaluate('k=>localStorage.getItem(k)',attempt_key) is None
        page.clock.set_fixed_time(datetime(2027,1,2,5,30,tzinfo=timezone.utc))
        expect(start).to_be_enabled(timeout=10000)
        expect(page.locator('.practice-window[data-practice-phase=live]')).to_be_visible()
        start.click()
        dialog=page.locator('dialog.exam-instructions[open]')
        dialog.get_by_role('button',name='Next',exact=True).click()
        dialog.locator('input[name="exam-instructions-mode"][value="strict"]').check()
        dialog.get_by_role('checkbox',name='I have read and understood the instructions.').check()
        dialog.get_by_role('button',name='I am ready to begin',exact=True).click()
        expect(page.locator('.ssc-mock-exam')).to_be_visible(timeout=30000)
        saved=page.evaluate('k=>JSON.parse(localStorage.getItem(k))',attempt_key)
        assert len(saved)==1 and saved[0]['mockId']=='cgl-2026-tier1-mock-06'
        attempt_url=page.url
        page.clock.set_fixed_time(datetime(2026,12,31,5,30,tzinfo=timezone.utc))
        page.goto(attempt_url,wait_until='domcontentloaded')
        expect(page.locator('.ssc-mock-exam')).to_be_visible(timeout=30000)
        assert page.evaluate('k=>JSON.parse(localStorage.getItem(k))[0].id',attempt_key)==saved[0]['id']
        submit_full_mock(page,cancel_first=True)
        expect(page.locator('#ssc-mock-result')).to_be_visible(timeout=30000)
        finished=page.evaluate('k=>JSON.parse(localStorage.getItem(k))[0]',attempt_key)
        assert finished['id']==saved[0]['id'] and finished['completedAt'] is not None
        page.clock.set_fixed_time(datetime(2027,1,4,5,30,tzinfo=timezone.utc))
        page.goto(route+'&mock=cgl-2026-tier1-mock-06',wait_until='domcontentloaded')
        expect(page.locator('.practice-window[data-practice-phase=past]')).to_be_visible(timeout=30000)
        expect(start).to_be_enabled()
        start.click()
        dialog=page.locator('dialog.exam-instructions[open]')
        dialog.get_by_role('button',name='Next',exact=True).click()
        dialog.locator('input[name="exam-instructions-mode"][value="strict"]').check()
        dialog.get_by_role('checkbox',name='I have read and understood the instructions.').check()
        dialog.get_by_role('button',name='I am ready to begin',exact=True).click()
        expect(page.locator('.ssc-mock-exam')).to_be_visible(timeout=30000)
        attempts=page.evaluate('k=>JSON.parse(localStorage.getItem(k))',attempt_key)
        assert len(attempts)==2 and next(a for a in attempts if a['id']==finished['id'])==finished
        assert any(a['id']!=finished['id'] and a['mockId']==finished['mockId'] for a in attempts)
        no_overflow(page)
    # The previously displayed live CGL 09 is now upcoming. Exact old
    # snapshots remain readable/resumable under the new start lock.
    with browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,service_workers="block") as context:
        page=context.new_page()
        page.clock.set_fixed_time(datetime(2026,12,31,5,30,tzinfo=timezone.utc))
        page.goto(base+"ssc/mock-tests/",wait_until="domcontentloaded")
        expect(page.locator(".ts-card[data-series-id=cgl-2026-tier1]")).to_be_visible(timeout=30000)
        old=page.evaluate("""({data,key})=>{const S=SarkariPeSSCData,now=Date.parse('2026-12-31T11:00:00+05:30'),id='cgl-2026-tier1-mock-09';const active=S.makeAttempt(data,id,now,'flexible');S.pause(active,now);S.save(localStorage,active);const done=S.makeAttempt(data,id,now,'strict');S.choose(done,0,done.questionOrder[0].answer,now);S.finish(done,now);S.save(localStorage,done);return {active:active.id,done:done.id,bytes:localStorage.getItem(key)}}""",{"data":data,"key":attempt_key})
        page.goto(base+"ssc/mock-tests/cgl-2026-tier1-mock-09/",wait_until="domcontentloaded")
        expect(page.get_by_role('button',name='Open Mock Test',exact=True)).to_be_disabled(timeout=30000)
        expect(page.locator(".practice-window-status")).to_have_text("Locked")
        assert page.evaluate("k=>localStorage.getItem(k)",attempt_key)==old["bytes"]
        page.get_by_role("link",name="Resume Saved Test",exact=True).click()
        expect(page.get_by_role("button",name="Resume Timer",exact=True)).to_be_visible(timeout=30000)
        assert page.evaluate("k=>localStorage.getItem(k)",attempt_key)==old["bytes"]
        page.goto(base+"ssc/mock-tests/cgl-2026-tier1-mock-09/result/",wait_until="domcontentloaded")
        expect(page.locator("#ssc-mock-result")).to_have_attribute("data-score","2",timeout=30000)
        assert page.evaluate("k=>localStorage.getItem(k)",attempt_key)==old["bytes"]
    for mock_id in ('mts-2025-cbe-mock-03','cgl-2026-tier1-mock-09','chsl-2026-tier1-mock-05','cgl-2026-tier1-mock-10','chsl-2026-tier1-mock-06','cgl-2026-tier1-mock-11','chsl-2026-tier1-mock-07','cgl-2026-tier1-mock-12'):
        mock=next(m for m in data['mocks'] if m['id']==mock_id)
        grouped=mock['profileId']=='mts-2025-cbe'
        mode='flexible' if grouped else 'strict'
        score='3' if grouped else '1.5'
        for width,height in [(1440,900),(390,844)]:
            with browser.new_context(viewport={'width':width,'height':height},is_mobile=width<600,has_touch=width<600,reduced_motion='reduce',service_workers='block') as context:
                page=context.new_page()
                from datetime import datetime, timezone
                page.clock.set_fixed_time(datetime(2027,1,18,5,30,tzinfo=timezone.utc))
                page.goto(base+'exams.html?exam=ssc&mocks=1&series='+mock['seriesId'],wait_until='domcontentloaded')
                card=page.locator('[data-ssc-mock="'+mock_id+'"]')
                expect(card).to_be_visible(timeout=30000)
                expect(card).to_contain_text(expected_ssc_mock_title(mock))
                expect(page.locator('.exam-rank-notice')).to_be_visible()
                page.evaluate("""()=>localStorage.setItem('nursing-marks-v1','[]')""")
                nursing=page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")
                card.get_by_text('Open Mock Test',exact=True).click()
                page.get_by_role('button',name='Open Mock Test',exact=True).click()
                dialog=page.locator('dialog.exam-instructions[open]')
                dialog.get_by_role('button',name='Next',exact=True).click()
                dialog.locator('input[name="exam-instructions-mode"][value="'+mode+'"]').check()
                if grouped:
                    expect(dialog.locator('.exam-instructions-facts')).to_contain_text('Session I: 0 · Session II: −1')
                    expect(dialog.locator('.exam-instructions-facts')).to_contain_text('270 combined practice')
                dialog.get_by_role('checkbox',name='I have read and understood the instructions.').check()
                dialog.get_by_role('button',name='I am ready to begin',exact=True).click()
                active=page.locator('.ssc-mock-exam')
                expect(active).to_have_attribute('data-ssc-mode',mode,timeout=30000)
                expect(page.locator('.exam-rank-notice')).to_have_count(0)
                for index,correct in [(0,True),(1,False)]:
                    q=rows[mock['questionIds'][index]]
                    expect(active.locator('.ssc-mock-stem')).to_have_text(q['text'])
                    for j,opt in enumerate(q['options']):
                        expect(active.locator('.ssc-option-text').nth(j)).to_have_text('ABCD'[j]+'. '+opt)
                    active.locator('input[name=ssc-mock-choice]').nth(q['answer'] if correct else (q['answer']+1)%4).check()
                    if index==0: page.get_by_role('button',name='Next Question',exact=True).click()
                submit_full_mock(page,cancel_first=True)
                result=page.locator('#ssc-mock-result')
                expect(result).to_have_attribute('data-score',score,timeout=30000)
                expect(result).to_have_attribute('data-right','1')
                expect(result).to_have_attribute('data-wrong','1')
                expect(result).to_have_attribute('data-blank',str(mock['questions']-2))
                saved=page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)
                assert len(saved)==1 and saved[0]['mockId']==mock_id and [q['id'] for q in saved[0]['questionOrder']]==mock['questionIds']
                page.reload(wait_until='domcontentloaded')
                expect(result).to_have_attribute('data-score',score,timeout=30000)
                assert page.evaluate("k=>JSON.parse(localStorage.getItem(k)||'[]')",attempt_key)==saved
                assert page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-')).sort().map(k=>[k,localStorage.getItem(k)]))""")==nursing
                no_overflow(page)
                print(f'{mock_id} actual options, {mode} scoring and immutable reload {width}x{height} passed.',flush=True)


def verify_stable_workspace_paint(browser):
    probe = """(() => {
      const result = window.__workspacePaint = {guardSeen:false, frames:0, wrongFrames:[], loadingFrames:0, loadingLabels:[], badPendingFrames:[], firstLoading:null, lastLoading:null, firstReady:null};
      const visible = el => {
        if(!el || !el.getClientRects().length) return false;
        for(let n=el;n;n=n.parentElement){
          const style=getComputedStyle(n);
          if(style.visibility==='hidden'||style.display==='none'||Number(style.opacity)===0)return false;
        }
        return true;
      };
      new MutationObserver(records=>{
        if(records.some(r=>r.attributeName==='data-workspace-boot' && r.oldValue===null))result.guardSeen=true;
      }).observe(document,{subtree:true,attributes:true,attributeOldValue:true,attributeFilter:['data-workspace-boot']});
      function frame(){
        const root=document.documentElement;
        if(document.body && [...document.styleSheets].some(s=>s.href?.includes('studio.css'))){
          result.frames++;
          if(root.dataset.workspaceBoot==='pending'){
            result.guardSeen=true;
            const shell=document.getElementById('workspace-startup'),panel=shell?.querySelector('[role="status"]');
            if(visible(panel)){
              result.loadingFrames++;
              if(result.firstLoading===null)result.firstLoading=performance.now();
              result.lastLoading=performance.now();
              const icon=panel.querySelector('.workspace-startup-indicator'),message=panel.querySelector('.workspace-startup-message'),rect=icon?.getBoundingClientRect();
              if(!visible(icon)||!rect||Math.abs(rect.x+rect.width/2-innerWidth/2)>1||Math.abs(rect.y+rect.height/2-innerHeight/2)>1||!message||getComputedStyle(message).clipPath==='none'||panel.children.length!==2||[...document.querySelectorAll('body>.topbar,body>main,body>footer')].some(visible))result.badPendingFrames.push('Not an isolated centered loading icon');
              const label=[panel.textContent,getComputedStyle(shell).backgroundColor];
              if(!result.loadingLabels.some(x=>JSON.stringify(x)===JSON.stringify(label)))result.loadingLabels.push(label);
            }
          }else if(result.guardSeen&&result.firstReady===null)result.firstReady=performance.now();
          const wrong=Array.from(document.querySelectorAll('.topbar nav:not(.studio-nav),#exam-main > section[aria-label="Exam workspaces"]')).filter(visible);
          if(wrong.length)result.wrongFrames.push(wrong.map(e=>e.textContent.slice(0,120)).join(' | '));
        }
        requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
    })()"""
    cases=[("?exam=nursing&library=1","studio.js","#library","My Progress","#progress-page"),
           ("exams.html?exam=ssc&library=1","exam-workspace.js","#exam-main","Metrics","#metrics"),
           ("exams.html?exam=all","exam-workspace.js","#exam-main","My Progress","#progress-page"),
           ("master-series.html","exam-nursing-shell.js","#main","Library","#library")]
    for width,height in [(1440,900),(390,844)]:
        for route,script,initial,next_title,after in cases:
            with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="no-preference") as ctx:
                ctx.add_init_script(probe)
                preset='midnight' if width<600 else 'mint'
                ctx.add_init_script(f"localStorage.setItem('sarkaripe-theme-preset-v1', '{preset}')")
                page=ctx.new_page()
                def delay(request):
                    time.sleep(.85)
                    request.continue_()
                page.route("**/"+script+"?*",delay)
                def assert_paint(family,title):
                    expect(page.locator("html")).not_to_have_attribute("data-workspace-boot","pending")
                    page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
                    report=page.evaluate("window.__workspacePaint")
                    assert report['guardSeen'] and report['frames']>0, report
                    assert not report['wrongFrames'], f"Transient old workspace links rendered: {report}"
                    assert report['loadingFrames']>0 and report['firstLoading']<report['firstReady'], report
                    assert report['lastLoading']-report['firstLoading']>=250, report
                    assert not report['badPendingFrames'], report
                    backgrounds=page.evaluate("()=>({preset:document.documentElement.dataset.themePreset})")
                    assert backgrounds['preset']==preset and report['loadingLabels']==[['Loading study resources…','rgb(17, 27, 45)' if preset=='midnight' else 'rgb(239, 247, 243)']],report
                    expect(page.locator('#workspace-startup')).to_have_count(0)
                    print(f"Workspace startup {family}/{title} {width}px {preset}: visible at {report['firstLoading']:.0f}ms, mounted at {report['firstReady']:.0f}ms under delayed script.",flush=True)
                page.goto(base+route)
                expect(page.locator(initial)).to_be_visible()
                family='SSC' if 'exam=ssc' in route else 'All exams' if 'exam=all' in route else 'Nursing'
                initial_title='Mock series' if 'master-series' in route else 'Home' if 'exam=all' in route else 'Library'
                assert_paint(family,initial_title)
                if 'master-series' in route:
                    # Different script on its Nursing Library destination; delay both.
                    page.route("**/studio.js?*",delay)
                page.locator('.studio-nav a[title="'+next_title+'"]').click()
                expect(page.locator(after)).to_be_visible()
                assert_paint(family,next_title)
                page.reload()
                expect(page.locator(after)).to_be_visible()
                assert_paint(family,next_title)
                no_overflow(page)
    # Failed or disabled scripts must not strand users on an invisible page.
    with browser.new_context() as ctx:
        page=ctx.new_page()
        page.route("**/exam-workspace.js?*",lambda request:request.abort())
        page.goto(base+"exams.html?exam=all")
        expect(page.locator("html")).not_to_have_attribute("data-workspace-boot","pending")
        expect(page.locator('#workspace-startup')).to_have_count(0)
        expect(page.locator('#exam-main > section[aria-label="Exam workspaces"]')).to_be_visible()
    with browser.new_context(java_script_enabled=False) as ctx:
        page=ctx.new_page()
        page.goto(base+"exams.html?exam=all")
        expect(page.locator('#exam-main > section[aria-label="Exam workspaces"]')).to_be_visible()
    print("Stable workspace paint: delayed Nursing/SSC scripts, sidebar clicks, refresh, mobile/desktop, actual loading frames, dark/mint themes, all-exams/master-series and failed/disabled JavaScript passed.",flush=True)



def verify_centered_route_data_gate(browser):
    # Hold actual asynchronous inventory/shard requests after scripts are ready.
    # Each case is isolated, and no live test attempt or synthetic learner data
    # is created. The DOM behind the loading icon must remain inaccessible.
    cases = [
        ("?exam=nursing", "home_metrics", "#daily-study .daily-progress-label"),
        ("?exam=nursing&library=1", "metrics", "#chapters .chapter"),
        ("?exam=nursing&progress=1", "metrics", "#progress-filter-toggle"),
        ("?exam=nursing&metrics=1", "metrics", "#metrics-totals"),
        ("?exam=nursing&resume=1", "metrics", "#resume-page"),
        ("master-series.html", "metrics", "#catalog .series-overview"),
        ("exams.html?exam=all", "home_metrics", "#home .exam-family-grid"),
        ("exams.html?exam=ssc", "manifest", "#home.ssc-workspace"),
        ("exams.html?exam=ssc&library=1", "manifest", "#library.ssc-workspace .chapter"),
        ("exams.html?exam=ssc&progress=1", "manifest", "#progress-page.ssc-workspace .ssc-progress-overview"),
        ("exams.html?exam=ssc&metrics=1", "manifest", "#metrics.ssc-workspace"),
        ("exams.html?exam=ssc&saved=1", "manifest", "#saved-page.ssc-workspace"),
        ("exams.html?exam=ssc&resume=1", "manifest", "#resume-page.ssc-workspace"),
        ("exams.html?exam=all&mocks=1", "metrics", "#exam-main .ts-filters"),
        ("exams.html?exam=ssc&mocks=1", "manifest", "#exam-main .ts-card[data-series-id='cgl-2026-tier1'] .ts-open"),
        ("exams.html?exam=ssc&mocks=1&series=cgl-2026-tier1&mock=cgl-2026-tier1-mock-01", "shard", "#ssc-mock-reader"),
    ]
    for width,height in [(1440,900),(390,844)]:
        for route, kind, ready in cases:
            with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce") as ctx:
                ctx.add_init_script("""(() => {
                  const mode=KIND,original=fetch.bind(window);let release;
                  const gate=new Promise(resolve=>release=resolve);
                  window.__releaseRouteData=()=>release();
                  window.__routeDataRequests=0;
                  window.fetch=(input,init)=>{
                    const path=new URL(typeof input==='string'?input:input.url||String(input),location.href).pathname;
                    const manifest=path.endsWith('/ssc-data/v2/manifest.json');
                    const matches=mode==='metrics'?path.endsWith('/study-metrics.json'):mode==='home_metrics'?path.endsWith('/study-home-metrics.json'):mode==='manifest'?manifest:path.includes('/ssc-data/v2/')&&!manifest;
                    if(!matches)return original(input,init);
                    window.__routeDataRequests++;
                    return gate.then(()=>original(input,init));
                  };
                })()""".replace("KIND",json.dumps(kind),1))
                page=ctx.new_page()
                page.goto(base+route,wait_until="domcontentloaded")
                page.wait_for_function("window.__routeDataRequests>0",timeout=30000)
                expect(page.locator("html")).to_have_attribute("data-workspace-boot","pending")
                expect(page.locator("#workspace-startup [role=status]")).to_have_count(1)
                icon=page.locator("#workspace-startup .workspace-startup-indicator")
                expect(icon).to_have_count(1)
                expect(icon).to_be_visible()
                geom=icon.evaluate("""e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return [r.x+r.width/2,r.y+r.height/2,innerWidth/2,innerHeight/2,s.animationName]}""")
                assert abs(geom[0]-geom[2])<=1 and abs(geom[1]-geom[3])<=1 and geom[4]=="none", (route,geom)
                expect(page.locator("#workspace-startup .workspace-startup-title")).to_have_count(0)
                assert page.locator("#workspace-startup .workspace-startup-message").evaluate("e=>getComputedStyle(e).clipPath!=='none'")
                expect(page.locator("body > .topbar")).to_be_hidden()
                expect(page.locator("body > main")).to_be_hidden()
                expect(page.locator("body > footer")).to_be_hidden()
                # A visible route heading is forbidden until the real data settles.
                expect(page.locator("h1:visible, h2:visible")).to_have_count(0)
                page.evaluate("window.__releaseRouteData()")
                expect(page.locator("#workspace-startup")).to_have_count(0,timeout=30000)
                expect(page.locator(ready).first).to_be_visible(timeout=30000)
                if ready=="#progress-filter-toggle":
                    expect(page.locator("#progress-filter")).to_be_enabled()
                    expect(page.locator("#progress-list")).to_have_attribute("aria-busy","false")
                    expect(page.locator(".progress-chapter-entry").first).to_be_visible()
                if "ts-open" in ready:
                    expect(page.locator(ready)).to_have_attribute("href","./ssc/mock-tests/cgl-2026-tier1/")
                if kind in ("metrics","home_metrics"):
                    assert page.evaluate("window.__routeDataRequests")==1, route
                if kind=="shard":
                    expect(page.get_by_role("button",name="Open Mock Test",exact=True)).to_be_visible()
                    assert page.evaluate("localStorage.getItem('sarkaripe-exam:ssc:attempts:v1')===null")
                no_overflow(page)
                print(f"Centered data-loading gate {width}px {route}: isolated icon, correct ready route, actual pending requests released.",flush=True)
    # A returning learner's detailed inventory is optional on the Home surface.
    # Store one authentic published question fingerprint in an isolated browser.
    # Hold the detailed fetch indefinitely without touching the local routine.
    for width,height in [(390,844),(1440,900)]:
        with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce") as ctx:
            data=ctx.request.get(base+"study-metrics.json").json()
            bank=next(row for c in data["chapters"] for row in c["records"] if row.get("questionKeys") and row.get("category")=="mcq")
            ctx.add_init_script("""(()=>{
              const fixture=FIXTURE,p=fixture.path,k=fixture.questionKeys[0],now=new Date(),day=[now.getFullYear(),String(now.getMonth()+1).padStart(2,'0'),String(now.getDate()).padStart(2,'0')].join('-');
              const routine=JSON.stringify({goal:50,days:{[day]:{[p]:[k]}},banks:{[p]:{questions:{[k]:{right:false,due:day}},total:fixture.questionKeys.length,last:day}},outcomes:{[day]:{[p]:{[k]:'incorrect'}}}});
              localStorage.setItem('nursing-routine-v1',routine);window.__routineBefore=routine;
              let release;const hold=new Promise(r=>release=r),original=fetch.bind(window);window.__releaseDetailedHome=release;window.__detailRequests=0;
              window.fetch=(input,init)=>{const path=new URL(typeof input==='string'?input:input.url||String(input),location.href).pathname;
                if(!path.endsWith('/study-metrics.json'))return original(input,init);window.__detailRequests++;return hold.then(()=>original(input,init))};
            })()""".replace("FIXTURE",json.dumps({"path":bank["path"],"questionKeys":bank["questionKeys"]}),1))
            page=ctx.new_page()
            page.goto(base+"exams.html?exam=all",wait_until="domcontentloaded")
            expect(page.locator("#workspace-startup")).to_have_count(0,timeout=15000)
            expect(page.locator('#home .exam-family-count[data-family="nursing"]')).to_contain_text("questions")
            expect(page.locator("#home .exam-daily-total strong")).to_have_text("1")
            assert page.evaluate("localStorage.getItem('nursing-routine-v1')===window.__routineBefore")
            no_overflow(page)
            page.goto(base+"?exam=nursing",wait_until="domcontentloaded")
            expect(page.locator("#workspace-startup")).to_have_count(0,timeout=15000)
            expect(page.locator("#daily-study .daily-progress-label")).to_contain_text("1 / 50")
            mains_count=sum(r.get("profile")=="norcet-mains-practice" and r.get("scoreable")==160 for r in data["masterSeries"]["records"])
            expect(page.locator("#master-series-entry")).to_contain_text(str(mains_count)+(" test" if mains_count==1 else " tests"))
            expect(page.locator("#weekly-challenge-panel .panel-text-link")).to_have_count(1)
            expect(page.get_by_text("Loading your personal practice recommendations…",exact=True)).to_be_visible()
            page.wait_for_function("window.__detailRequests>0",timeout=10000)
            assert page.evaluate("localStorage.getItem('nursing-routine-v1')===window.__routineBefore")
            page.evaluate("window.__releaseDetailedHome()")
            expect(page.get_by_text("Loading your personal practice recommendations…",exact=True)).to_have_count(0,timeout=30000)
            expect(page.locator('#daily-study [data-action-kind="revision"]')).to_contain_text("Revise questions due")
            assert page.evaluate("localStorage.getItem('nursing-routine-v1')===window.__routineBefore")
            no_overflow(page)
            print(f"Returning Home {width}px: authentic routine, visible shell before detailed data, exact revision after load, unchanged bytes.",flush=True)
    # A genuinely slow fetch does not produce an indefinite spinner. Accelerate
    # only the startup timeout, not question/session timers or unrelated work.
    with browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True) as ctx:
        ctx.add_init_script("""(()=>{
          const oldSetTimeout=window.setTimeout.bind(window);
          window.setTimeout=(fn,ms,...args)=>oldSetTimeout(fn,ms===20000&&String(fn).includes('showStartupDelay')?350:ms,...args);
          const fetcher=window.fetch.bind(window);let release;
          const held=new Promise(resolve=>release=resolve);window.__finishSlowRoute=release;
          window.fetch=(input,init)=>new URL(typeof input==='string'?input:input.url||String(input),location.href).pathname.endsWith('/ssc-data/v2/manifest.json')?held.then(()=>fetcher(input,init)):fetcher(input,init);
        })()""")
        page=ctx.new_page()
        page.goto(base+"exams.html?exam=ssc&metrics=1",wait_until="domcontentloaded")
        expect(page.locator("#workspace-startup [role=alert]")).to_be_visible(timeout=10000)
        expect(page.get_by_role("button",name="Try again",exact=True)).to_be_visible()
        expect(page.locator("body > main")).to_be_hidden()
        page.evaluate("window.__finishSlowRoute()")
        expect(page.locator("#workspace-startup")).to_have_count(0,timeout=30000)
        expect(page.locator("#metrics.ssc-workspace")).to_be_visible(timeout=30000)
    print("Centered loader: slow route states, nested SSC question shards, reduced motion and actionable timeout all passed.",flush=True)


try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        verify_stable_workspace_paint(browser)
        verify_centered_route_data_gate(browser)
        verify_canonical_chapter_pyq(browser)
        verify_progress_filter_loading(browser)
        verify_railway_native_mock(browser)
        verify_exam_switcher(browser)
        verify_ssc_full_mock_fixture(browser)
        verify_ssc_v2_network_and_offline(browser)
        verify_ssc_published_mock(browser)
        verify_mts_grouped_mock(browser)
        verify_cpo_scalar_mock(browser)
        verify_cgl_m08_mock(browser)
        verify_result_share_fixture(browser)
        verify_chsl_m04_mock(browser)
        verify_held_ssc_mocks(browser)
        verify_study_backup(browser)
        desktop = browser.new_context(viewport={"width": 1440, "height": 900})
        page = desktop.new_page()
        page.on("console", lambda message: print("BROWSER ERROR:",message.text,flush=True) if message.type=="error" else None)
        page.on("pageerror",lambda error: print("PAGE ERROR:",error,flush=True))
        # Dedicated personal routes; existing storage and Home panels remain intact.
        personal = desktop.new_page()
        personal.goto(base + "?saved=1")
        # First-paint guard must work even before deferred app initialization.
        # New visitors follow the operating system; a legacy explicit choice wins.
        personal.emulate_media(color_scheme="dark")
        personal.evaluate("()=>{localStorage.removeItem('nursing-theme');localStorage.removeItem('sarkaripe-theme-preset-v1')}")
        personal.route("**/app.js?*", lambda route: route.abort())
        personal.goto(base + "?saved=1")
        expect(personal.locator("html")).to_have_attribute("data-theme","dark")
        expect(personal.locator("html")).to_have_attribute("data-theme-preset","midnight")
        assert personal.evaluate("getComputedStyle(document.documentElement).backgroundColor === 'rgb(17, 27, 45)'")
        assert personal.evaluate("localStorage.getItem('sarkaripe-theme-preset-v1')===null")
        personal.unroute("**/app.js?*")
        personal.goto(base + "?saved=1")
        expect(personal.locator("#saved-page")).to_be_visible(timeout=30000)
        expect(personal.locator("html")).to_have_attribute("data-theme","dark")
        expect(personal.locator("#theme .theme-preset-trigger")).to_be_visible()
        assert personal.evaluate("SarkariPeThemes.get().preference")=="system"
        personal.evaluate("localStorage.setItem('nursing-theme','light')")
        personal.route("**/app.js?*", lambda route: route.abort())
        personal.goto(base + "?resume=1")
        expect(personal.locator("html")).to_have_attribute("data-theme","light")
        expect(personal.locator("html")).to_have_attribute("data-theme-preset","sky")
        expect(personal.locator("html")).to_have_attribute("data-initial-page","inner")
        expect(personal.locator("#home")).to_be_hidden()
        assert personal.evaluate("getComputedStyle(document.documentElement).backgroundColor === 'rgb(237, 246, 255)'")
        expect(personal.locator("#theme .theme-preset-trigger")).to_be_visible()
        assert personal.evaluate("SarkariPeThemes.get().preference")=="sky"
        assert personal.evaluate("localStorage.getItem('sarkaripe-theme-preset-v1')===null")
        personal.unroute("**/app.js?*")
        personal.emulate_media(color_scheme="light")
        personal.evaluate("localStorage.setItem('nursing-theme','dark')")
        personal.route("**/app.js?*", lambda route: route.abort())
        personal.goto(base + "?resume=1")
        expect(personal.locator("html")).to_have_attribute("data-theme","dark")
        expect(personal.locator("html")).to_have_attribute("data-theme-preset","midnight")
        expect(personal.locator("#theme .theme-preset-trigger")).to_be_visible()
        assert personal.evaluate("SarkariPeThemes.get().preference")=="midnight"
        assert personal.evaluate("getComputedStyle(document.documentElement).backgroundColor === 'rgb(17, 27, 45)'")
        assert personal.evaluate("localStorage.getItem('sarkaripe-theme-preset-v1')===null")
        personal.unroute("**/app.js?*")
        personal.evaluate("localStorage.removeItem('nursing-theme')")
        personal.goto(base + "?saved=1")
        expect(personal.locator("#saved-page")).to_be_visible(timeout=30000)
        expect(personal.locator("#home")).to_be_hidden()
        expect(personal.locator("#marks .empty-state")).to_be_visible()
        personal.evaluate("""()=>localStorage.setItem('nursing-marks-v1',JSON.stringify([{path:'Chapters/Cardiovascular-System/MCQs/Cardiovascular-Additional-Clinical-MCQs-56.md',stem:'A patient has a stroke volume of 42 mL and a heart rate of 110/min. What is the estimated cardiac output?'}]))""")
        personal.goto(base + "#bookmarks")
        expect(personal.locator("#saved-page")).to_be_visible(timeout=30000)
        expect(personal.locator("#home")).to_be_hidden()
        assert personal.evaluate("new URL(location.href).searchParams.get('saved')==='1' && !location.hash")
        expect(personal.locator("#marks .saved-stem")).to_contain_text("estimated cardiac output?")
        expect(personal.locator("#marks .saved-chapter")).to_have_text("Cardiovascular System")
        expect(personal.locator("#marks .saved-practice-link")).to_be_visible()
        expect(personal.locator("#marks .mark-row button")).to_be_visible()
        assert personal.locator("#marks .saved-practice-link").get_attribute("href").endswith("&session=saved")
        assert personal.locator("#marks .saved-practice-link").evaluate("""a=>{const u=new URL(a.href);return u.searchParams.get('session')==='saved'&&u.searchParams.get('question')===document.querySelector('#marks .saved-stem').textContent&&SarkariPeStudyRoutes.sourceFromURL(u)==='Chapters/Cardiovascular-System/MCQs/Cardiovascular-Additional-Clinical-MCQs-56.md'&&!u.pathname.includes('&')}""")
        assert personal.locator("#marks .saved-stem").evaluate("""a=>{const u=new URL(a.href);return u.searchParams.get('question')===a.textContent&&SarkariPeStudyRoutes.sourceFromURL(u)==='Chapters/Cardiovascular-System/MCQs/Cardiovascular-Additional-Clinical-MCQs-56.md'&&!u.pathname.includes('&')}""")
        assert personal.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")
        personal.evaluate("localStorage.removeItem('nursing-marks-v1')")
        personal.evaluate("localStorage.setItem('nursing-last','Chapters/Respiratory-System/README.md')")
        personal.goto(base + "?resume=1")
        expect(personal.locator("#resume-page")).to_be_visible(timeout=30000)
        expect(personal.locator("#home")).to_be_hidden()
        expect(personal.locator("#recent-panel .personal-preview-link")).to_have_count(0)
        expect(personal.locator("#resume-page [data-pending-videos]")).to_have_count(0)
        expect(personal.locator("#recent .resource-question-count")).to_have_count(0)
        assert personal.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")
        expect(personal.locator("#recent .recent-card").first).to_be_visible(timeout=30000)
        assert personal.locator("#recent .recent-card").first.evaluate("a=>SarkariPeStudyRoutes.sourceFromURL(new URL(a.href)).startsWith(\'Chapters/Respiratory-System/\')")
        expect(personal.locator("#recent .recent-card .recent-continue").first).to_have_text("→")
        expect(personal.locator("#recent .resume-scope-meta:visible")).to_have_count(0)
        assert "Study collection" not in personal.locator("#recent").inner_text()
        assert personal.locator("#recent").evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(\' \').length===1"), "Resume should keep a compact reading list"
        assert personal.locator("#recent .recent-card").first.evaluate("e=>e.getBoundingClientRect().height<=170 && e.scrollWidth<=e.clientWidth+2"), "Resume card should fit its compact row"
        personal.evaluate("localStorage.removeItem('nursing-last')")
        personal.close()
        # The source must be the exact checkout; raw-main outages cannot affect Markdown reading.
        for source in ("Chapters/NORCET-Full-Chapter-Index.md", sample):
            response=page.request.get(base+"source-cache/"+source)
            assert response.ok and response.body()==(site.parent/source).read_bytes(), source
        page.route("https://raw.githubusercontent.com/**/*.md", lambda route: route.abort())
        page.goto(base+"?exam=nursing")
        cards = page.locator("#chapters .chapter")
        expect(page.locator("#daily-study .daily-action").first).to_be_visible(timeout=30000)
        verify_compact_challenges(page)
        verify_daily_palette(page)
        expect(page.locator(".hero-library")).to_be_visible()
        expect(page.locator(".hero-library")).to_have_attribute("href","./nursing/")
        assert page.locator(".hero").evaluate("e=>getComputedStyle(e).animationName==='none'")
        assert page.locator("#theme").evaluate("e=>getComputedStyle(e).webkitTapHighlightColor==='rgba(0, 0, 0, 0)'")
        assert page.locator(".topbar nav > a, .topbar nav > details > summary").all_text_contents() == ["Home", "Library", "Mock series", "My Progress", "Metrics", "Saved", "Resume"]
        expect(page.locator("#nav-more")).to_have_count(0)
        expect(page.locator(".hero-mock-series")).to_have_attribute("href","./norcet/mock-tests/")
        expect(page.locator(".hero-mock-series")).to_be_visible()
        expect(page.locator(".topbar .brand-mark img")).to_have_attribute("src","./favicon.svg?v=3-justmockai")
        expect(page.locator("footer a[href*=study-backup]")).to_have_count(0)
        assert page.locator(".hero-mock-series").bounding_box()["height"] >= 44
        expect(page.locator("#home > a[href*=master-series]")).to_have_count(0)
        expect(page.locator("#library")).to_be_hidden()
        expect(page.locator("#home #library")).to_have_count(0)
        expect(cards).to_have_count(0)
        for panel_id in ("#recent-panel","#daily-panel","#performance-panel"):
            expect(page.locator(panel_id)).to_have_attribute("open","")
        for panel_id in ("#video-resume-panel","#saved-panel"):
            expect(page.locator(panel_id)).not_to_have_attribute("open","")
            expect(page.locator(panel_id+" > .study-panel-body")).to_be_hidden()
        count = int(page.locator("#chapter-total").text_content())
        assert count >= 35, f"Expected at least 35 chapters, found {count}"
        expect(page.locator("#daily-study")).to_be_visible()
        expect(page.locator(".daily-progress-label strong")).to_have_text("0 / 50 MCQs")
        expect(page.locator(".study-day")).to_have_count(7)
        expect(page.locator(".study-day-date")).to_have_count(7)
        assert page.locator(".study-day").evaluate_all("els=>els.map(e=>e.dataset.day).join()===Array.from({length:7},(_,i)=>offsetDay(localDay(),-i)).join()")
        expect(page.locator("#welcome-date")).to_have_text(__import__("re").compile(r"\d{4}"))
        expect(page.locator("#welcome-greeting")).to_contain_text("Ready to learn?")
        assert page.locator("#welcome-date").evaluate("e=>e.dateTime===localDay()")
        assert page.locator(".study-day-date").first.evaluate("e=>e.textContent===new Date(localDay()+'T12:00:00').toLocaleDateString('en-IN',{day:'numeric',month:'short'})")
        expect(page.locator(".topbar .github-link")).to_have_count(0)
        assert page.evaluate("()=>DOMPurify.version==='3.4.17'")
        # Presentation-only source link policy: retain evidence labels, official PDFs and videos.
        assert page.evaluate("""()=>{const holder=document.createElement('div'),raw='[**Provider report**](https://www.nprep.in/example) · [Provider file](https://storage.googleapis.com/nprep-f64b1.firebasestorage.app/example.pdf) · [Official PDF](https://www.aiims.edu/example.pdf) · [Video](https://www.youtube.com/watch?v=example) · [Lookalike host](https://nprep.in.example.org/sample)',before=raw;renderQuiz(holder,raw,'Chapters/Respiratory-System/MCQs/Example.md');const links=[...holder.querySelectorAll('a[href]')].map(a=>[a.textContent,a.href]);return raw===before&&holder.querySelector('span strong')?.textContent==='Provider report'&&holder.textContent.includes('Provider file')&&!links.some(([label])=>label.startsWith('Provider'))&&links.some(([label,href])=>label==='Official PDF'&&href==='https://www.aiims.edu/example.pdf')&&links.some(([label,href])=>label==='Video'&&href.startsWith('https://www.youtube.com/'))&&links.some(([label,href])=>label==='Lookalike host'&&href==='https://nprep.in.example.org/sample')}""")
        assert page.evaluate("""()=>{const holder=document.createElement('div');holder.innerHTML=DOMPurify.sanitize('<details><summary>Answer</summary><p>Safe text</p></details><script>unsafe</script><img src=x onerror=unsafe>',{ADD_TAGS:['details','summary'],FORBID_TAGS:['style','iframe','form'],FORBID_ATTR:['style','srcset']});return !!holder.querySelector('details summary')&&!holder.querySelector('script,[onerror]')}""")
        assert page.locator(".topbar").evaluate("e=>getComputedStyle(e).position")== "sticky"
        # React shell deliberately changes desktop navigation to a collapsible rail.
        expect(page.locator("html")).to_have_class(__import__("re").compile(r"studio-react"))
        assert page.locator(".studio-nav").bounding_box()["width"] >= 200
        page.locator(".studio-rail-toggle").click()
        expect(page.locator("body")).to_have_class(__import__("re").compile(r"studio-rail-collapsed"))
        assert page.locator(".studio-nav").bounding_box()["width"] <= 80
        page.reload()
        expect(page.locator("body")).to_have_class(__import__("re").compile(r"studio-rail-collapsed"))
        assert page.locator(".studio-nav").bounding_box()["width"] <= 80
        page.locator(".studio-rail-toggle").click()
        expect(page.locator("body")).not_to_have_class(__import__("re").compile(r"studio-rail-collapsed"))
        page.locator(".studio-find").click()
        expect(page.locator(".studio-search-dialog")).to_be_visible()
        assert page.locator(".studio-search-dialog").bounding_box()["width"]<=391
        expect(page.locator(".studio-search-box > svg")).to_have_count(0)
        expect(page.locator(".studio-search-box input")).to_be_focused()
        assert page.locator(".studio-search-box button").bounding_box()["height"]>=44
        assert page.locator(".topbar .brand .brand-accent").evaluate("e=>parseFloat(getComputedStyle(e).marginInlineStart)>0 && e.textContent==='AI'")
        page.locator(".studio-search-box input").fill("respiratory")
        expect(page.locator(".studio-search-results a[href='./nursing/respiratory-system/']")).to_be_visible()
        expect(page.locator(".studio-search-results a[href*='/nursing/respiratory-system/study/folders/mcqs-']")).to_be_visible()
        expect(page.locator(".studio-search-results a").last).to_have_attribute("href","./nursing/?q=respiratory")
        page.keyboard.press("Escape")
        expect(page.locator(".studio-search-dialog")).to_be_hidden()
        expect(page.locator(".studio-find")).to_be_focused()
        page.locator(".hero-library").focus()
        page.keyboard.press("Control+k")
        expect(page.locator(".studio-search-dialog")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.locator(".hero-library")).to_be_focused()

        # V11.2: actual computed layout, keyboard focus and daily milestone grid.
        expect(page.locator("#home #library-overview")).to_have_count(0)
        totals=json.loads((site/"study-metrics.json").read_text(encoding="utf-8"))["totals"]
        kinds=("mcq","mock","pyq","imported","embedded")
        total_label=page.evaluate("(n)=>n.toLocaleString('en-IN')",sum(totals[k] for k in kinds))
        expect(page.locator("#home-question-inventory")).to_have_count(0)
        expect(page.locator("#library-overview")).to_be_hidden()
        expect(page.locator("#performance-panel")).to_have_attribute("open","")
        expect(page.locator(".performance-period")).to_have_count(3)
        verify_ambient_cards(page,".performance-period",3)
        expect(page.locator(".performance-detail")).to_have_count(0)
        expect(page.locator(".performance-period[data-period=daily] .period-accuracy .period-badge-value")).to_have_text("—")
        assert page.locator(".performance-period").evaluate_all("""cards=>{const labels=['Accuracy','Correct','Incorrect','Unanswered'];const rows=cards.map(c=>[...c.querySelectorAll('.period-badge')]);return cards.length===3&&rows.every(r=>r.map(x=>x.querySelector('.period-badge-label').textContent).join('|')===labels.join('|'))&&rows[0].every((x,i)=>rows.every(r=>Math.abs(r[i].getBoundingClientRect().top-x.getBoundingClientRect().top)<2&&Math.abs(r[i].getBoundingClientRect().height-x.getBoundingClientRect().height)<2&&getComputedStyle(r[i]).backgroundColor===getComputedStyle(x).backgroundColor))}""")
        page.evaluate("""()=>{const d=emptyRoutine(),q=[{id:'1',stem:'Fixture A',options:['A','B','C','D'],key:'A'},{id:'2',stem:'Fixture B',options:['A','B','C','D'],key:'B'},{id:'3',stem:'Fixture C',options:['A','B','C','D'],key:'C'}];updateRoutine(d,'fixture',q,{1:'A',2:'A'},localDay(),true);saveRoutine(d);document.dispatchEvent(new CustomEvent('study-progress-change'))}""")
        expect(page.locator(".performance-period[data-period=daily] strong")).to_have_text("2")
        expect(page.locator(".performance-period[data-period=daily] .period-wrong .period-badge-value")).to_have_text("1")
        expect(page.locator(".performance-period[data-period=daily] .period-skips .period-badge-value")).to_have_text("1")
        expect(page.locator(".performance-period[data-period=daily] .period-accuracy .period-badge-value")).to_have_text("50.0%")
        expect(page.locator(".performance-period[data-period=daily] .period-correct .period-badge-value")).to_have_text("1 / 2")
        expect(page.locator(".performance-period[data-period=daily] .period-wrong .period-badge-sub")).to_have_text("50.0%")
        expect(page.locator(".performance-period[data-period=daily] .period-skips .period-badge-sub")).to_have_text("33.3% skipped")
        assert page.locator(".performance-period").evaluate_all("""cards=>{const labels=['Accuracy','Correct','Incorrect','Unanswered'];const rows=cards.map(c=>[...c.querySelectorAll('.period-badge')]);return cards.length===3&&rows.every(r=>r.map(x=>x.querySelector('.period-badge-label').textContent).join('|')===labels.join('|'))&&rows[0].every((x,i)=>rows.every(r=>Math.abs(r[i].getBoundingClientRect().top-x.getBoundingClientRect().top)<2&&Math.abs(r[i].getBoundingClientRect().height-x.getBoundingClientRect().height)<2&&getComputedStyle(r[i]).backgroundColor===getComputedStyle(x).backgroundColor))}""")
        expect(page.locator(".performance-detail")).to_have_count(0)
        page.evaluate("()=>{const d=loadRoutine();delete d.outcomes;saveRoutine(d);document.dispatchEvent(new CustomEvent('study-progress-change'))}")
        expect(page.locator(".performance-period[data-period=daily] .period-accuracy .period-badge-value")).to_have_text("50.0%")
        expect(page.locator(".performance-period[data-period=weekly] strong")).to_have_text("2")
        expect(page.locator(".performance-period[data-period=monthly] strong")).to_have_text("2")
        page.evaluate("()=>{localStorage.removeItem(routineKey);document.dispatchEvent(new CustomEvent('study-progress-change'))}")
        expect(page.locator(".performance-period[data-period=daily] strong")).to_have_text("0")
        assert page.locator(".hero").bounding_box()["height"]<=240, f"Desktop Home hero exceeds 240px: {page.locator('.hero').bounding_box()['height']:.1f}px"
        assert page.locator("#performance-panel").bounding_box()["y"]>page.locator("#daily-study").bounding_box()["y"]
        assert page.evaluate("()=>{const a=document.querySelector('#performance-panel'),b=document.querySelector('#daily-panel'),w=document.querySelector('#weak-topics-panel'),h=document.querySelector('#test-history-panel');return b.nextElementSibling===a&&!!(a.compareDocumentPosition(w)&Node.DOCUMENT_POSITION_FOLLOWING)&&!!(w.compareDocumentPosition(h)&Node.DOCUMENT_POSITION_FOLLOWING)}")
        expect(page.locator(".daily-week-details")).to_have_attribute("open","")
        expect(page.locator(".study-day.today")).to_be_visible()
        expect(page.locator(".week-highlights .week-highlight")).to_have_count(3)
        verify_ambient_cards(page,".week-highlights .week-highlight",3)
        expect(page.locator(".week-summary-title")).to_have_text("Last 7 days")
        expect(page.locator(".week-breakdown-title")).to_have_text("Day-by-day activity")
        expect(page.locator(".week-summary-days")).to_contain_text("/ 7 days studied")
        expect(page.locator(".week-summary-count")).to_contain_text("MCQs studied")
        period_height=page.locator(".performance-periods").bounding_box()["height"]
        print("V12.10 measured performance grid height:",period_height,page.locator(".performance-period").evaluate_all("els=>els.map(e=>({height:e.getBoundingClientRect().height,width:e.getBoundingClientRect().width,display:getComputedStyle(e).display,badges:[...e.querySelectorAll('.period-badge')].map(b=>({height:b.getBoundingClientRect().height,text:b.innerText}))}))"),flush=True)
        assert period_height<=280, f"Performance grid height {period_height} exceeds 280px"
        assert page.locator("#home-performance").evaluate("e=>!e.innerText.toLowerCase().includes('graded')")
        assert page.locator(".daily-week-details").evaluate("e=>!e.innerText.toLowerCase().includes('graded') && e.scrollWidth<=e.clientWidth+2")
        expect(page.locator(".study-day.no-activity .week-idle-label").first).to_be_visible()
        expect(page.locator(".study-day.today .week-outcome")).to_have_count(4)
        page.locator(".daily-week-details>summary").click()
        expect(page.locator(".study-day.today")).to_be_hidden()
        page.locator(".daily-week-details>summary").click()
        expect(page.locator(".study-day.today")).to_be_visible()
        print("V11.7 compact desktop overview dimensions:",page.locator(".hero").bounding_box()["height"],page.locator("#performance-panel").bounding_box()["height"],flush=True)
        assert page.locator(".daily-milestones").evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(' ').length")==4
        page.keyboard.press("Tab")
        page.locator("#library-link").focus()
        assert page.locator("#library-link").evaluate("e=>getComputedStyle(e).outlineStyle==='solid' && parseFloat(getComputedStyle(e).outlineWidth)>=2")
        assert page.locator("#library-link").bounding_box()["height"]>=43
        print("V11.2 desktop homepage, daily milestones and keyboard focus passed.",flush=True)
        page.locator("#library-link").click()
        expect(page.locator("#library")).to_be_visible()
        expect(page.locator("#home")).to_be_hidden()
        expect(page.locator("#library-link")).to_have_attribute("aria-current","page")
        assert __import__("urllib.parse",fromlist=["urlsplit"]).urlsplit(page.url).path.endswith("/nursing/")
        expect(cards).to_have_count(count,timeout=30000)
        expect(page.locator("#library #library-overview")).to_be_visible()
        expect(page.locator("#library .library-deck-title")).to_have_text("Staff Nurse chapter library")
        totals=json.loads((site/"study-metrics.json").read_text(encoding="utf-8"))["totals"]
        kinds=("mcq","mock","pyq","imported","embedded")
        expect(page.locator("#mcq-total")).to_have_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",sum(totals[k] for k in kinds)))
        for kind in kinds:
            expect(page.locator("#question-count-"+kind)).to_have_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",totals[kind]))
        expect(page.locator("#question-breakdown")).to_be_visible()
        expect(page.locator("#question-breakdown")).not_to_contain_text("practice slots")
        assert page.locator(".stats>.stat").count()==7
        assert page.locator(".stats").evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(' ').length")==7
        assert page.locator(".stats").bounding_box()["height"]<=110
        assert page.locator(".chapter-group").count() >= 8
        page.goto(base+"#library")
        expect(cards).to_have_count(count,timeout=30000)
        expect(page.locator("#home")).to_be_hidden()
        assert "?library=1" in page.url and not page.url.endswith("#library")
        page.locator("#home-link").click()
        expect(page.locator("#home")).to_be_visible()
        expect(page.locator("#library")).to_be_hidden()
        for panel_id in ("#recent-panel","#daily-panel","#performance-panel"):
            expect(page.locator(panel_id)).to_have_attribute("open","")
        for panel_id in ("#video-resume-panel","#saved-panel"):
            expect(page.locator(panel_id)).not_to_have_attribute("open","")
            expect(page.locator(panel_id+" > .study-panel-body")).to_be_hidden()
        page.locator("#library-link").click()
        expect(cards).to_have_count(count,timeout=30000)
        assert page.locator("#library .library-toolbar").evaluate("e=>{const pad=parseFloat(getComputedStyle(e).paddingLeft);return pad>=12&&Math.abs(e.querySelector('h1').getBoundingClientRect().left-e.getBoundingClientRect().left-pad)<2}")
        toolbar=page.locator("#library-results .library-results-toolbar")
        expect(toolbar.locator("#count")).to_be_visible()
        expect(toolbar.locator("#master-series-entry")).to_be_visible()
        assert toolbar.evaluate("""e=>{const h=e.querySelector('h2').getBoundingClientRect(),c=e.querySelector('#count').getBoundingClientRect(),a=e.querySelector('#master-series-entry').getBoundingClientRect(),r=e.getBoundingClientRect();return Math.abs((h.top+h.height/2)-(c.top+c.height/2))<3&&Math.abs((c.top+c.height/2)-(a.top+a.height/2))<3&&r.height<=60}"""), "Library result heading/count/series should share a compact aligned desktop row"
        print("V12.5 desktop dedicated Library, legacy route and expanded Home passed.",flush=True)
        assert page.locator('.chapter-card').filter(has_text='Nursing Foundations').get_by_text('Revision',exact=True).count()==0
        expect(page.locator("#library-filters")).to_be_hidden()
        expect(page.locator(".chapter-card-details[open]")).to_have_count(0)
        page.locator("#library-search-toggle").click()
        page.locator("#search").fill("Respiratory")
        expect(cards).to_have_count(1)
        primary=page.locator(".primary-chapter-links")
        expect(page.locator(".chapter-card .chapter .resource-question-count")).to_have_count(0)
        expect(primary.locator("a[data-study-section=Mock-Tests] .study-tag[data-kind=mock]")).to_be_visible()
        assert primary.locator("a[data-study-section=MCQs] .study-tag[data-kind=mock]").count()==0
        header=page.locator(".chapter-card .chapter")
        assert header.bounding_box()["height"]<=85
        print(f"Single chapter inventory desktop header {header.bounding_box()['height']:.1f}px; four direct tiles, no header counts.",flush=True)
        for section in ("MCQs","Concepts","Mock-Tests","Previous-Year-Questions"):
            expect(primary.locator(f"a[data-study-section='{section}']")).to_be_visible()
        page.locator("#clear-library").click()
        expect(cards).to_have_count(count)
        expect(page.locator("#clear-library")).not_to_be_visible()
        page.locator("#group-filter").select_option(index=1)
        assert 0 < cards.count() < count
        page.locator("#group-filter").select_option("")
        expect(cards).to_have_count(count)
        theme_picker=page.locator("#theme .theme-preset-trigger")
        theme_menu=page.locator("#theme .theme-preset-menu")
        expect(theme_picker).to_have_count(1)
        expect(theme_picker).to_be_visible()
        expect(page.locator("#theme select")).to_have_count(0)
        assert theme_picker.bounding_box()["height"]>=44
        expect(theme_picker).to_have_attribute("aria-expanded","false")
        theme_picker.focus()
        theme_picker.press("Enter")
        expect(theme_menu).to_be_visible()
        expect(theme_picker).to_have_attribute("aria-expanded","true")
        assert theme_menu.locator('[role="menuitemradio"]').evaluate_all("items=>items.map(e=>e.dataset.themeOption)")==["system","sky","mint","sand","midnight","forest","ember"]
        page.keyboard.press("Escape")
        expect(theme_menu).to_be_hidden()
        expect(theme_picker).to_be_focused()
        page.emulate_media(color_scheme="light")
        theme_picker.click()
        theme_menu.locator('[data-theme-option="system"]').click()
        expect(page.locator("html")).to_have_attribute("data-theme-preset","daylight")
        assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--theme-action').trim()")=="#635bff"
        page.emulate_media(color_scheme="dark")
        expect(page.locator("html")).to_have_attribute("data-theme-preset","midnight")
        page.emulate_media(color_scheme="light")
        expect(page.locator("html")).to_have_attribute("data-theme-preset","daylight")
        # Explicit Sky has its own blue action and canvas, unlike System daylight.
        for preset,scheme,bg,canvas,accent,root_color,paper,nav_surface,active_tint in (
            ("sky","light","#edf6ff","#edf6ff","#1766b0","rgb(237, 246, 255)","#ffffff","#edf6ff","#dcecff"),
            ("mint","light","#eff7f3","#eaf6ef","#196550","rgb(234, 246, 239)","#f9fefa","#f0faf4","#e0f2e9"),
            ("sand","light","#f8f3e9","#f8f3e9","#825021","rgb(248, 243, 233)","#fffcf6","#fff8ec","#f3e7d4"),
            ("midnight","dark","#111b2d","#111b2d","#a7ceff","rgb(17, 27, 45)","#1b293d","#17243a","#2b4160"),
            ("forest","dark","#14241e","#14241e","#a0e1bc","rgb(20, 36, 30)","#1d3329","#1a3026","#304e3d"),
            ("ember","dark","#151310","#151310","#ffaf75","rgb(21, 19, 16)","#211e1b","#1c1916","#3f2a20")):
            theme_picker.click()
            expect(theme_menu).to_be_visible()
            option=theme_menu.locator(f'[role="menuitemradio"][data-theme-option="{preset}"]')
            expect(option).to_be_visible()
            option.click()
            expect(theme_menu).to_be_hidden()
            expect(theme_picker).to_be_focused()
            assert page.evaluate("SarkariPeThemes.get().preference")==preset
            expect(page.locator("html")).to_have_attribute("data-theme-preset",preset)
            expect(page.locator("html")).to_have_attribute("data-theme",scheme)
            try:
                page.wait_for_function("(color)=>getComputedStyle(document.documentElement).backgroundColor===color",arg=root_color,timeout=3000)
            finally:
                actual=page.evaluate("""()=>{const s=getComputedStyle(document.documentElement);return [s.backgroundColor,...['--bg','--workspace-canvas','--accent','--theme-action','--ds-action','--ds-on-action','--ds-action-border'].map(v=>s.getPropertyValue(v).trim().toLowerCase()),s.colorScheme]}""")
                action,on_action,border=("#1766b0","#ffffff","#1766b0") if preset=="sky" else (accent,{"mint":"#ffffff","sand":"#ffffff","midnight":"#15273d","forest":"#162e22","ember":"#29180f"}[preset],accent)
                assert actual==[root_color,bg,canvas,accent,action,action,on_action,border,scheme], (preset,actual)
            rgb=lambda value: "rgb("+", ".join(str(int(value[i:i+2],16)) for i in (1,3,5))+")"
            role_colors=page.evaluate("""()=>{const q=s=>getComputedStyle(document.querySelector(s));return [q('.topbar').backgroundColor,q('.studio-nav').backgroundColor,q('#library-link').backgroundColor,q('#library-link').color,q('#library-link').borderTopColor,q('.chapter-card').backgroundColor]}""")
            assert role_colors==[rgb(nav_surface),rgb(nav_surface),rgb(active_tint),rgb(accent),rgb(border),rgb(paper)], (preset,role_colors)
            if preset=="ember":
                contrast=page.evaluate("""()=>{const s=getComputedStyle(document.documentElement),v=k=>s.getPropertyValue(k).trim(),lum=c=>{const rgb=c.slice(1).match(/../g).map(h=>parseInt(h,16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4);return rgb[0]*.2126+rgb[1]*.7152+rgb[2]*.0722},ratio=(a,b)=>{const [x,y]=[lum(v(a)),lum(v(b))].sort((a,b)=>b-a);return (x+.05)/(y+.05)};return [ratio('--ink','--paper'),ratio('--muted','--paper'),ratio('--accent','--accent-bg'),ratio('--theme-on-action','--theme-action'),ratio('--theme-on-action','--theme-action-hover'),ratio('--focus','--paper')]}""")
                assert min(contrast)>=4.5, contrast
                patterned=page.locator("#library .chapter-card").first
                assert "radial-gradient" in patterned.evaluate("el=>getComputedStyle(el).backgroundImage")
                assert patterned.evaluate("""el=>{document.body.dataset.mockSession='active';try{return getComputedStyle(el).backgroundImage==='none'}finally{delete document.body.dataset.mockSession}}""")
                theme_picker.press("ArrowDown")
                page.keyboard.press("Escape")
                expect(theme_picker).to_be_focused()
                assert theme_picker.evaluate("el=>getComputedStyle(el).outlineColor")=="rgb(255, 186, 134)"
        theme_picker.click()
        theme_menu.locator('[data-theme-option="sky"]').click()
        expect(theme_menu).to_be_hidden()
        expect(page.locator("html")).to_have_attribute("data-theme","light")
        hrefs = cards.evaluate_all("(items) => items.map(a => a.href)")
        assert len(set(hrefs)) == count
        inventory_at_start=json.loads((site/"study-metrics.json").read_text(encoding="utf-8"))
        chapter_ids=cards.evaluate_all("els=>els.map(e=>SarkariPeStudyRoutes.sourceFromURL(new URL(e.href)).split('/')[1])")
        assert set(chapter_ids)=={c["id"] for c in inventory_at_start["chapters"]}
        assert len(chapter_ids)==len(set(chapter_ids))
        if "Nervous-System" in chapter_ids and "Neurological-System" in chapter_ids:
            expect(page.locator('.chapter[href="./nursing/nervous-system/"]')).to_contain_text("legacy")
            expect(page.locator('.chapter[href="./nursing/neurological-system/"]')).to_have_count(1)
        assert page.evaluate("()=>completeLibrary('',{chapters:[{id:'Future-Chapter',name:'Future Chapter'}]}).map(c=>c.id).join(',')")=="Future-Chapter"
        print(f"V11.5 all {count} inventory chapters reachable with original identities.",flush=True)
        catalog_at_start=json.loads((site/"site-catalog.json").read_text(encoding="utf-8"))
        from urllib.parse import parse_qs, urlsplit
        shortcuts=page.locator(".chapter-links a").evaluate_all("(links) => links.map(a => SarkariPeStudyRoutes.sourceFromURL(new URL(a.href)))")
        for href in shortcuts:
            assert href, "Unresolved native chapter shortcut"
            target=href.rstrip("/")
            if href.endswith("/"):
                assert target in catalog_at_start["directories"], f"Missing navigation directory: {target}"
            else:
                parent=target.rsplit("/",1)[0]
                assert any(entry["path"]==target and entry["type"]=="file" for entry in catalog_at_start["directories"].get(parent,[])), f"Missing navigation document: {target}"
                assert (site/"source-cache"/target).is_file(), f"Missing packaged source: {target}"
        print(f"All {len(shortcuts)} chapter resource shortcuts match real repository folders or documents.",flush=True)
        no_overflow(page)
        for href in hrefs:
            page.goto(href)
            ready(page)
        print(f"All {count} chapter pages loaded in Chromium", flush=True)
        page.goto(base+"?metrics=1&chapter=Nursing-Foundations")
        expect(page.locator("#metrics-totals .metric-tile")).to_have_count(5,timeout=30000)
        verify_ambient_cards(page,"#metrics-totals .metric-tile",5)
        verify_mission_goal(page,inventory_at_start)
        verify_compact_mock_series(browser)
        verify_master_series(page,inventory_at_start)
        expect(page.locator(".mock-draft-total")).to_have_count(0)
        expect(page.locator("#metrics-method")).to_have_count(0)
        expect(page.locator("#metrics-chapter")).to_have_value("Nursing-Foundations")
        expect(page.locator("#metrics-personal .history-month")).to_have_count(12)
        expect(page.locator("#metrics-personal .history-period")).to_have_count(3)
        for target in ("#history-panel-toggle","#metrics-summary-panel"):
            panel=page.locator(target)
            panel.locator(":scope > summary").click()
            expect(panel.locator(":scope > .study-panel-body")).to_be_hidden()
            panel.locator(":scope > summary").click()
            expect(panel.locator(":scope > .study-panel-body")).to_be_visible()
        expect(page.locator("#metrics-filter-panel")).to_be_hidden()
        expect(page.locator("#metrics-filter-toggle")).to_have_attribute("aria-expanded","false")
        page.locator("#metrics-filter-toggle").click()
        expect(page.locator("#metrics-filter-panel")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.locator("#metrics-filter-panel")).to_be_hidden()
        page.locator("#metrics-filter-toggle").click()
        # Temporary isolated fixture, restore exactly before the existing integration suite.
        page.evaluate("""()=>{window.historyFixtureBackup=localStorage.getItem(routineKey);const d=emptyRoutine();const t=localDay();d.days[t]={'fixture':['one','one','two']};d.days['2020-12-15']={'fixture':['old']};localStorage.setItem(routineKey,JSON.stringify(d));document.dispatchEvent(new CustomEvent('study-progress-change'))}""")
        expect(page.locator('[data-period=today] .history-solved')).to_have_text("2")
        expect(page.locator('[data-period=week] .history-solved')).to_have_text("2")
        expect(page.locator('[data-period=month] .history-solved')).to_have_text("2")
        assert page.locator("#study-history-year option").count()>=5
        page.locator("#metrics-personal .history-disclosure > summary").first.click()
        page.locator("#study-history-year").select_option("2020")
        expect(page.locator('[data-month="2020-12"] .history-month-solved')).to_have_text("1")
        page.evaluate("""()=>{if(window.historyFixtureBackup===null)localStorage.removeItem(routineKey);else localStorage.setItem(routineKey,window.historyFixtureBackup);document.dispatchEvent(new CustomEvent('study-progress-change'))}""")
        no_overflow(page)
        verify_month_outcomes(page)
        print("V11.3 calendar totals, year navigation and historical activity passed.",flush=True)
        assert page.locator("#metrics-chapter").bounding_box()["height"]>=43
        expect(page.locator("#metrics-list")).to_have_count(0)
        expect(page.locator(".metric-chapter")).to_have_count(0)
        metrics=json.loads((site/"study-metrics.json").read_text(encoding="utf-8"))
        chapter=next(c for c in metrics["chapters"] if c["id"]=="Nursing-Foundations")
        expect(page.locator('#metrics-totals [data-category=mcq] strong')).to_have_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",sum(r["scoreable"] for r in chapter["records"] if r["category"] in ("mcq","imported","embedded"))))
        page.goto(base+"?progress=1&chapter=Nursing-Foundations")
        expect(page.locator(".progress-inventory .inventory-donut-center strong")).to_have_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",len(set(k for r in chapter["records"] for k in r["questionKeys"]))))
        expect(page.locator(".inventory-note, .video-library-note")).to_have_count(0)
        expect(page.locator("#progress-summary")).not_to_contain_text("completion excludes drafts")
        expect(page.locator(".completion-chapter > summary .progress-inventory-label")).to_have_count(0)
        expand_folders(page,"progress","mcq")
        expect(page.locator(".progress-chapter-shortcuts a")).to_have_count(4)
        assert page.locator(".progress-chapter-shortcuts a,.completion-chapter-actions .completion-reset").evaluate_all("els=>els.every(e=>e.getBoundingClientRect().height>=43&&parseFloat(getComputedStyle(e,'::before').top)>0)")
        expect(page.locator("#progress-page")).not_to_contain_text("resources done")
        assert page.evaluate("""()=>{const r={path:'fixture',kind:'mock',slots:4,scoreable:3,signature:'sig',questionKeys:['a','b','c']},marks={fixture:{slots:4,signature:'sig'}},routine={banks:{fixture:{questions:{a:{}}}}},s=progressLearningSummary([r],marks,routine);return s.checked===1&&s.scoreable===3&&s.mockComplete===1&&s.mockTotal===1}""")
        assert page.locator(".completion-resource").first.evaluate("e=>{const a=e.querySelector('.completion-resource-link').getBoundingClientRect(),c=e.querySelector('.completion-control').getBoundingClientRect();return c.left>=a.right-1&&Math.abs(c.top-a.top)<=1}")
        expect(page.locator(".completion-category[data-kind=mcq] > summary .progress-inventory-label")).to_contain_text("available question")
        expect(page.locator(".completion-resource-link .progress-inventory-label").first).to_be_visible()
        no_overflow(page)
        page.goto(base+"?"+urlencode({"doc":"Chapters/Nursing-Foundations/Previous-Year-Questions/01-Nursing-Process-Reported-Evidence.md"}))
        ready(page)
        expect(page.locator(".pyq-card").first).to_be_visible()
        expect(page.locator(".pyq-card").first.locator(".pyq-options li")).to_have_count(4)
        official_exam_source=page.locator(".pyq-card").first.locator(".pyq-exam-source a")
        expect(official_exam_source).to_be_visible()
        expect(official_exam_source).to_have_attribute("href","https://gmch.chdadmnrectt.in/pdf/qns-ans-booklet-2025.pdf")
        expect(page.locator(".pyq-card a[href*='testbook.com']")).to_have_count(0)
        expect(page.locator(".pyq-card").first.locator(".pyq-explanation")).not_to_have_attribute("open","")
        page.locator(".pyq-card").first.locator(".pyq-explanation summary").click()
        expect(page.locator(".pyq-card").first.locator(".pyq-explanation")).to_contain_text("Retrieved source")
        expect(page.locator(".pyq-card").first.locator(".pyq-source-links a.video-link").first).to_be_visible()
        no_overflow(page)
        print("Metrics totals, topic filter, PYQ cards, original explanation and source video links passed.",flush=True)
        # Unified previous-year practice uses the actual published source identities.
        anatomy_pyq="Chapters/Anatomy-and-Physiology/Previous-Year-Questions/"
        page.goto(base+"?"+urlencode({"doc":anatomy_pyq}))
        ready(page)
        clean_pyq=page.locator("#unified-pyq")
        slots=int(clean_pyq.get_attribute("data-source-slots"))
        assert slots==int(clean_pyq.get_attribute("data-interactive"))+int(clean_pyq.get_attribute("data-source-cards"))
        summary=clean_pyq.locator(".unified-pyq-summary")
        interactive_count=clean_pyq.get_attribute("data-interactive")
        expect(summary).to_contain_text(interactive_count+" practice questions")
        assert "matching questions" not in summary.inner_text()
        expect(clean_pyq.locator(".unified-pyq-filters")).to_be_hidden()
        clean_pyq.get_by_role("button",name="Show question filters").click()
        clean_pyq.get_by_role("searchbox",name="Search previous year questions").fill("no matching pyq phrase xyz")
        expect(summary).to_contain_text("0 matching questions · "+interactive_count+" practice questions")
        page.goto(base+"?"+urlencode({"doc":"Chapters/Respiratory-System/Previous-Year-Questions/"}))
        ready(page)
        respiratory=page.locator("#unified-pyq")
        first=respiratory.locator(".unified-pyq-card").first
        expect(first).to_be_visible()
        expect(first.locator(".pyq-exam-badge")).to_have_count(1)
        assert first.locator(".unified-pyq-prompt").evaluate_all("els=>els.every(e=>!/^\\s*[🟢🔵🟣⚪]/u.test(e.textContent.trim()))")
        assert page.evaluate("()=>{const p=pyqPromptParts('- 🟣 AIIMS NORCET 2026 — related practice\\nClinical detail');return p.prompt==='Clinical detail'&&p.notes.includes('AIIMS NORCET')}")
        icon=first.locator(".unified-pyq-bookmark")
        assert icon.inner_text() in ("☆","★") and icon.bounding_box()["width"]>=44
        expect(respiratory.locator(".unified-pyq-filters")).to_be_hidden()
        respiratory.locator(".unified-pyq-resources > summary").click()
        expect(respiratory.locator('.unified-pyq-resources a[href*="/readme-"]')).to_have_count(0)
        print("Respiratory compact PYQ card height:",first.bounding_box()["height"],flush=True)
        pyq_folder="Chapters/Nursing-Foundations/Previous-Year-Questions/"
        pyq_records=[r for r in chapter["records"] if r["category"]=="pyq"]
        page.goto(base+"?"+urlencode({"doc":pyq_folder}))
        ready(page)
        unified=page.locator("#unified-pyq")
        expect(unified).to_have_attribute("data-source-slots",str(sum(r["slots"] for r in pyq_records)))
        expect(unified).to_have_attribute("data-scoreable",str(sum(r["scoreable"] for r in pyq_records)))
        expect(unified).to_have_attribute("data-interactive",str(sum(r["scoreable"] for r in pyq_records)))
        assert int(unified.get_attribute("data-source-cards"))>0
        expect(page.locator("#content h1:visible")).to_have_count(0)
        expect(unified.locator(".unified-pyq-resources")).not_to_have_attribute("open","")
        expect(page.locator(".reader-progress-link")).to_have_count(0)
        toolbar=unified.locator(".collection-reader-toolbar")
        expect(toolbar.get_by_role("button",name="Focus mode")).to_be_visible()
        toolbar.get_by_role("button",name="Focus mode").click()
        expect(page.locator("#focus-study")).to_have_attribute("aria-pressed","true")
        toolbar.get_by_role("button",name="Exit focus").click()
        expect(page.locator("#focus-study")).to_have_attribute("aria-pressed","false")
        toolbar.get_by_role("button",name="Start timer").click()
        toolbar.get_by_role("button",name="Pause timer").click()
        expect(toolbar.get_by_role("button",name="Resume timer")).to_be_visible()
        expect(page.locator(".tracked-resource-card")).to_have_count(0)
        # Original unscored evidence belongs in the source archive, never normal practice.
        expect(unified.locator(".unified-pyq-filters")).to_be_hidden()
        unified.get_by_role("button",name="Show question filters").click()
        search=unified.get_by_role("searchbox",name="Search previous year questions")
        search.fill("Cheyne")
        expect(unified.locator('.unified-pyq-card[data-source-path$="03C-Respiration-Reported-Evidence.md"]')).to_have_count(0)
        expect(unified.locator('.unified-pyq-card:not([data-mode="interactive"])')).to_have_count(0)
        archive=unified.locator(".unified-pyq-resources")
        archive.locator(":scope > summary").click()
        expect(archive.locator('a[href*="/03c-respiration-reported-evidence-"]')).to_be_visible()
        archive.locator(":scope > summary").click()
        search.fill("")
        exams=unified.get_by_role("combobox",name="Exam")
        exams.select_option("NORCET")
        assert unified.locator(".unified-pyq-card").count()>0
        assert unified.locator(".unified-pyq-card .unified-pyq-meta").evaluate_all("els=>els.every(e=>[...e.children].some(c=>c.classList.contains('pyq-exam-badge')&&c.textContent.startsWith('NORCET')))")
        exams.select_option("all")
        # Check a single item from a multi-item source while keeping its other existing
        # fingerprints. The unified chapter page must never create a synthetic progress bank.
        multi=next(r for r in pyq_records if r["scoreable"]>=2)
        search.fill(multi["title"])
        interactive=unified.locator('.unified-pyq-card[data-mode=interactive][data-source-path="'+multi["path"]+'"]').first
        expect(interactive).to_be_visible()
        path=interactive.get_attribute("data-source-path")
        key=interactive.get_attribute("data-question-key")
        backup=page.evaluate("()=>localStorage.getItem(routineKey)")
        timing_before=page.evaluate('([p,k])=>readQuestionTimings(p,k).map(r=>questionTimingKey(r))',[path,key])
        try:
            info=page.evaluate("""async([p,k])=>{const items=parseBank(await read(p)).items,q=items.find(x=>practiceKey(x)===k),other=items.find(x=>practiceKey(x)!==k);const d=emptyRoutine();if(other)updateRoutine(d,p,items,{[other.id]:other.key});localStorage.setItem(routineKey,JSON.stringify(d));return {key:q.key,other:other?practiceKey(other):null,total:items.length}}""",[path,key])
            assert info["total"]>=2, "Expected a real multi-question source"
            previous=interactive.locator("input[type=radio][value='"+info["key"]+"']")
            previous.check()
            interactive.get_by_role("button",name="Check answer").click()
            expect(interactive).to_have_attribute("data-outcome","correct")
            expect(interactive.locator(".unified-pyq-explanation")).to_be_visible()
            timing_new=page.evaluate("""([p,k,before])=>readQuestionTimings(p,k).filter(r=>!before.includes(questionTimingKey(r)))""",[path,key,timing_before])
            assert len(timing_new)==1 and timing_new[0]["mode"]=="pyq" and timing_new[0]["outcome"]=="correct" and timing_new[0]["durationMs"] is not None, timing_new
            assert page.evaluate("""([p,k,other,total,folder])=>{const d=loadRoutine(),b=d.banks[p];return b.total===total&&b.questions[k].right&&(!other||b.questions[other].right)&&!d.banks[folder]}""",[path,key,info["other"],info["total"],pyq_folder])
        finally:
            page.evaluate('([p,k,before])=>{for(const r of readQuestionTimings(p,k))if(!before.includes(questionTimingKey(r)))localStorage.removeItem(questionTimingKey(r))}',[path,key,timing_before])
            page.evaluate("""v=>{if(v===null)localStorage.removeItem(routineKey);else localStorage.setItem(routineKey,v);document.dispatchEvent(new CustomEvent('study-progress-change'))}""",backup)
        no_overflow(page)
        # Exact direct source URLs remain functional and provide a single-route return.
        page.goto(base+"?"+urlencode({"doc":pyq_folder+"03C-Respiration-Reported-Evidence.md"}))
        ready(page)
        expect(page.locator(".pyq-card").first).to_be_visible()
        expect(page.locator(".unified-pyq-document-link")).to_be_visible()
        assert page.locator(".unified-pyq-document-link").evaluate("(a,p)=>SarkariPeStudyRoutes.sourceFromURL(new URL(a.href))===p",pyq_folder)
        print("Unified chapter PYQ study, national filter, legacy source cards and original-path progress passed.",flush=True)
        # A chapter overview uses Assets/... relative to its own directory.
        page.goto(base + "?" + urlencode({"doc":"Chapters/Respiratory-System/README.md"}))
        ready(page)
        # Mixed source documents must appear in MCQ practice, not the Theory folder.
        mixed_prefix="Chapters/Cardiovascular-System/Concepts/"
        mixed_names=("Cardiovascular-System-Master-Guide.md","Extra-High-Yield-Concepts-and-MCQs.md")
        page.goto(base+"?"+urlencode({"doc":mixed_prefix}))
        ready(page)
        for name in mixed_names:
            expect(page.locator(".file-card[href='"+page.evaluate("p=>SarkariPeStudyRoutes.nativeHref(p)",mixed_prefix+name)+"']")).to_have_count(0)
        mixed_notes=page.locator("#reader-theory-notes")
        if mixed_notes.count():
            expect(mixed_notes).not_to_have_attribute("open","")
            mixed_notes.locator(":scope > summary").click()
        expect(page.locator(".file-card").first).to_be_visible()
        page.goto(base+"?"+urlencode({"doc":"Chapters/Cardiovascular-System/MCQs/"}))
        ready(page)
        mcq=page.locator("#unified-mcq")
        expect(mcq).to_be_visible()
        expect(mcq.locator(".unified-pyq-card[data-mode=interactive]").first).to_be_visible()
        assert mcq.locator(".unified-pyq-card").count()<=12
        # Preserve original identity and within-difficulty ordering, including banks with no Easy items.
        expect(mcq.locator(".unified-pyq-card[data-mode=interactive]")).to_have_count(12)
        assert page.evaluate("""()=>{const sample=['medium','difficult','medium','unknown','difficult'].map((difficulty,i)=>({ordinal:i+1,indexed:{difficulty,position:i+1}})),before=JSON.stringify(sample),ordered=chapterPracticeOrder(sample);return ordered.map(x=>x.ordinal).join(',')==='1,3,2,5,4'&&ordered[0]===sample[0]&&JSON.stringify(sample)===before}""")
        assert page.evaluate("""async()=>{const metrics=await getMetrics(),chapter='Cardiovascular-System',index=await fetch('question-index/'+chapter+'.json?build='+metrics.sourceCommit).then(r=>r.json()),rows=index.sections.mcq.flatMap(bank=>bank.questions.map(indexed=>({indexed,path:bank.path}))).map((r,i)=>({...r,ordinal:i+1})),ordered=chapterPracticeOrder(rows).slice(0,12),cards=[...document.querySelectorAll('#unified-mcq .unified-pyq-card')];return cards.length===ordered.length&&cards.every((card,i)=>card.dataset.sourcePath===ordered[i].path&&card.dataset.questionKey===ordered[i].indexed.fingerprint&&card.querySelector('.unified-pyq-number').textContent==='Question '+(i+1))}""")

        expect(mcq.locator(".unified-mcq-resources")).not_to_have_attribute("open","")
        # Compact reader: filters start closed and remain keyboard-reversible.
        expect(mcq.locator("#chapter-question-filters")).to_be_hidden()
        toggle=mcq.get_by_role("button",name="Show question filters")
        toggle.click()
        expect(mcq.get_by_role("searchbox",name="Search chapter MCQs")).to_be_visible()
        mcq.get_by_role("searchbox",name="Search chapter MCQs").press("Escape")
        expect(mcq.locator("#chapter-question-filters")).to_be_hidden()
        expect(mcq.get_by_role("button",name="Start timer")).to_be_visible()
        mcq.get_by_role("button",name="Start timer").click()
        expect(mcq.get_by_role("button",name="Pause timer")).to_be_visible()
        mcq.get_by_role("button",name="Pause timer").click()
        expect(mcq.get_by_role("button",name="Resume timer")).to_be_visible()
        expect(mcq.locator(".unified-pyq-card[data-mode=interactive] .unified-pyq-source-link")).to_have_count(0)
        # An indexed practice answer must retain the original bank identity and timing.
        item=mcq.locator(".unified-pyq-card[data-mode=interactive]").first
        item_path,item_key=item.get_attribute("data-source-path"),item.get_attribute("data-question-key")
        saved_routine=page.evaluate("()=>localStorage.getItem(routineKey)")
        saved_timing=page.evaluate("([p,k])=>readQuestionTimings(p,k).map(r=>questionTimingKey(r))",[item_path,item_key])
        try:
            page.bring_to_front()
            answer=page.evaluate("""async([p,k])=>parseBank(await read(p)).items.find(q=>practiceKey(q)===k).key""",[item_path,item_key])
            item.locator("input[type=radio][value='"+answer+"']").check()
            item.get_by_role("button",name="Check answer").click()
            expect(item).to_have_attribute("data-outcome","correct")
            expect(item.locator(".question-outcome-label")).to_have_text("✓ Correct")
            assert page.evaluate("([p,k])=>loadRoutine().banks[p].questions[k].right",[item_path,item_key])
            times=page.evaluate("([p,k,b])=>readQuestionTimings(p,k).filter(r=>!b.includes(questionTimingKey(r)))",[item_path,item_key,saved_timing])
            assert len(times)==1 and times[0]["mode"]=="learning" and times[0]["durationMs"] is not None,times
        finally:
            page.evaluate("([p,k,b,v])=>{for(const r of readQuestionTimings(p,k))if(!b.includes(questionTimingKey(r)))localStorage.removeItem(questionTimingKey(r));if(v===null)localStorage.removeItem(routineKey);else localStorage.setItem(routineKey,v)}",[item_path,item_key,saved_timing,saved_routine])
        mcq.locator(".unified-mcq-resources > summary").click()
        for name in mixed_names:
            expect(page.locator(".file-card[href='"+page.evaluate("p=>SarkariPeStudyRoutes.nativeHref(p)",mixed_prefix+name)+"']")).to_be_visible()
        page.goto(base+"?"+urlencode({"doc":mixed_prefix+mixed_names[0]}))
        ready(page)
        expect(page.locator("#reader-kind")).to_have_text("MCQ practice · includes theory notes")
        expect(page.locator("#reader-kind")).to_have_attribute("data-kind","mcq")
        expect(page.locator("#sections [aria-current=page]")).to_have_attribute("data-study-section","MCQs")
        expect(page.locator("#practice")).to_be_attached()
        expect(page.locator("#content h1")).to_contain_text("Cardiovascular System")
        assert page.evaluate("""async()=>{const d=await getMetrics();return Object.values(d.resources).every(m=>m.type!=='Theory'||!m.slots)}""")
        no_overflow(page)
        page.goto(base+"?"+urlencode({"doc":"Chapters/Renal-and-Urinary-System/Concepts/Acute-Kidney-Injury.md"}))
        ready(page)
        expect(page.locator("#practice")).to_have_count(0)
        expect(page.locator("#content h1")).to_be_visible()
        print("Mixed guides isolated from Theory; original reader path and interactive practice retained.",flush=True)
        # A section-specific index only presents its own resource category.
        for scoped_path,kind in [
            ("Chapters/Nursing-Foundations/MCQs/Nursing-Foundations-Topic-Wise-MCQ-Index.md","mcq"),
            ("Chapters/Nursing-Foundations/Mock-Tests/Nursing-Foundations-Mock-Test-Plan.md","mock"),
            ("Chapters/Nursing-Foundations/Previous-Year-Questions/Nursing-Foundations-Previous-Year-Questions-Index.md","pyq"),
        ]:
            page.goto(base+"?"+urlencode({"doc":scoped_path}))
            ready(page)
            expect(page.locator(".compact-index")).to_have_attribute("data-scope",kind)
            expect(page.locator(".index-resource-group")).to_have_count(1)
            expect(page.locator(".index-resource-group")).to_have_attribute("data-kind",kind)
            expect(page.locator("#original-index")).not_to_have_attribute("open","")
            group=page.locator(".index-resource-group")
            group.locator(":scope > summary").click()
            assert group.locator(".index-link-list a[href]").evaluate_all("(els,kind)=>els.every(a=>{const p=SarkariPeStudyRoutes.sourceFromURL(new URL(a.href));return p&&indexLinkKind(p,getResourceMeta(p))===kind})",kind), scoped_path
            no_overflow(page)
        map_path="Chapters/Anatomy-and-Physiology/Concepts/Anatomy-and-Physiology-Topic-Coverage-Map.md"
        page.goto(base+"?"+urlencode({"doc":map_path}))
        ready(page)
        assert page.evaluate("SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)")=="Chapters/Anatomy-and-Physiology/Concepts/"
        expect(page.locator(".file-card[href='"+page.evaluate("p=>SarkariPeStudyRoutes.nativeHref(p)",map_path)+"']")).to_have_count(0)
        expect(page.locator("#original-index")).to_have_count(0)
        expect(page.locator("#reader-concept-videos")).to_be_visible()
        no_overflow(page)
        page.goto(base+"?"+urlencode({"doc":map_path})+"#topics-to-study")
        ready(page)
        expect(page.locator("#topics-to-study")).to_be_visible()
        expect(page.locator("#original-index")).to_have_count(0)
        page.goto(base+"?"+urlencode({"doc":map_path,"source":"1"}))
        ready(page)
        expect(page.locator("#topics-to-study")).to_be_visible()
        expect(page.locator("#original-index")).to_have_count(0)
        assert page.locator("#source").evaluate("a=>SarkariPeStudyRoutes.sourceFromURL(new URL(a.href)).endsWith(\'Topic-Coverage-Map.md\')&&new URL(a.href).searchParams.get(\'source\')===\'1\'")
        assert page.evaluate("isEditorialCoverageMap(SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)) && !isEditorialCoverageMap(SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document),{type:\'Mixed theory and MCQ practice\',slots:1})")
        allocation_path="Chapters/Nursing-Foundations/Concepts/05-IPC-Cross-Chapter-Allocation.md"
        page.goto(base+"?"+urlencode({"doc":allocation_path}))
        ready(page)
        assert page.evaluate("SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)")=="Chapters/Nursing-Foundations/Concepts/"
        expect(page.locator(".file-card[href='"+page.evaluate("p=>SarkariPeStudyRoutes.nativeHref(p)",allocation_path)+"']")).to_have_count(0)
        assert page.evaluate("p=>!isEditorialCoverageMap(p,{type:'Study guide',slots:1})",allocation_path)
        page.goto(base+"?"+urlencode({"doc":allocation_path,"source":"1"}))
        ready(page)
        expect(page.locator("#content")).to_contain_text("15 cross-chapter references")
        candidate_path="Chapters/Endocrine-System/Batch-01-Candidate-Checkpoint.md"
        page.goto(base+"?"+urlencode({"doc":candidate_path}))
        ready(page)
        assert page.evaluate("SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)")=="Chapters/Endocrine-System/README.md"
        assert page.evaluate("p=>isEditorialCoverageMap(p)&&!isLearnerHiddenDoc(p,{slots:1,type:'Topic MCQs'})",candidate_path)
        page.goto(base+"?"+urlencode({"doc":candidate_path,"source":"1"}))
        ready(page)
        expect(page.locator("#content")).to_contain_text("Authoring inventory")
        archive_path="Chapters/Biochemistry-and-Pathology/Previous-Year-Questions/Biochemistry-and-Pathology-Past-Paper-Research-Register.md"
        page.goto(base+"?"+urlencode({"doc":archive_path}))
        ready(page)
        assert page.evaluate("p=>SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)===p&&isArchivalEvidenceDoc(p)&&!isEditorialCoverageMap(p)",archive_path)
        page.goto(base+"?"+urlencode({"doc":"Chapters/Biochemistry-and-Pathology/Previous-Year-Questions/"}))
        ready(page)
        expect(page.locator("#unified-pyq .unified-pyq-card[data-source-path='"+archive_path+"']")).to_have_count(0)
        page.locator("#unified-pyq .unified-pyq-resources > summary").click()
        expect(page.locator('#unified-pyq .unified-pyq-resources a[href*="/biochemistry-and-pathology-past-paper-research-register-"]')).to_have_count(0)
        audit_path="Chapters/Nursing-Foundations/Concepts/Individual-Topic-Coverage-Audit.md"
        page.goto(base+"?"+urlencode({"doc":"Chapters/Nursing-Foundations/Concepts/"}))
        ready(page)
        expect(page.locator(".file-card[href='"+page.evaluate("p=>SarkariPeStudyRoutes.nativeHref(p)",audit_path)+"']")).to_have_count(0)
        assert page.evaluate("p=>isArchivalEvidenceDoc(p)&&!isLearnerHiddenDoc(p,{slots:1,type:'Theory'})",audit_path)
        page.goto(base+"?"+urlencode({"doc":audit_path}))
        ready(page)
        assert page.evaluate("p=>SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)===p",audit_path)
        # Three reviewed zero-slot editorial notes are excluded from learner
        # navigation but their direct original source routes remain readable.
        for evidence_path,phrase in (
            ("Chapters/Infection-Control-and-Microbiology/Concepts/Individual-Topic-Expansion-Audit.md","provisional working inventory"),
            ("Chapters/Infection-Control-and-Microbiology/Concepts/Individual-Topic-Coverage-and-Quality-Audit.md","structural check"),
            ("Chapters/Child-Health-Nursing/Concepts/Batch-04-Developmental-and-Family-Care-Audit.md","Actual corrections")
        ):
            folder=evidence_path.rsplit("/",1)[0]+"/"
            page.goto(base+"?"+urlencode({"doc":folder}))
            ready(page)
            assert evidence_path not in page.locator(".file-card[href]").evaluate_all("els=>els.map(a=>SarkariPeStudyRoutes.sourceFromURL(new URL(a.href)))")
            assert page.evaluate("p=>{const m=getResourceMeta(p);return m.slots===0&&m.type==='Research and evidence notes'&&isArchivalEvidenceDoc(p,m)&&!isLearnerHiddenDoc(p,{...m,slots:1})&&!isLearnerHiddenDoc(p,{...m,type:'Theory'})}",evidence_path)
            page.goto(base+"?"+urlencode({"doc":evidence_path}))
            ready(page)
            assert page.evaluate("p=>SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)===p",evidence_path)
            expect(page.locator("#content")).to_contain_text(phrase)
        theory_path="Chapters/Nursing-Foundations/Concepts/01A-Nursing-Process-and-Care-Planning.md"
        page.goto(base+"?"+urlencode({"doc":theory_path}))
        ready(page)
        expect(page.locator("#content")).not_to_contain_text("Allocation does not duplicate authorship")
        expect(page.locator("#content")).to_contain_text("Think of the nursing process as a systematic way to care for a patient")
        expect(page.locator('#content > p a[href*="A_Y7DtgZbyg"]')).to_have_count(1)
        expect(page.locator('#content > p a[href*="Nczi2xT76QA"]')).to_have_count(1)
        page.goto(base+"?"+urlencode({"doc":theory_path,"source":"1"}))
        ready(page)
        expect(page.locator("#content")).to_contain_text("Allocation does not duplicate authorship")
        guide_path="Chapters/Nursing-Management-and-Education/Concepts/04-Quality-Improvement-and-Audit.md"
        page.goto(base+"?"+urlencode({"doc":guide_path}))
        ready(page)
        assert page.evaluate("p=>SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)===p&&!isLearnerHiddenDoc(p)",guide_path)
        expect(page.locator("#content")).to_contain_text("Quality improvement")
        page.goto(base+"?"+urlencode({"doc":"Chapters/Respiratory-System/Revision/"}))
        ready(page)
        expect(page.locator(".file-card").first).to_be_visible()
        assert page.locator(".file-card").evaluate_all("(els)=>els.every(a=>SarkariPeStudyRoutes.sourceFromURL(new URL(a.href)).includes('/Revision/'))")
        no_overflow(page)
        page.goto(base+"?"+urlencode({"doc":"Chapters/Respiratory-System/README.md"}))
        ready(page)
        verify_chapter_folders(page)
        original_index=page.locator("#original-index")
        if original_index.count():
            original_index.locator("summary").first.click()
        overview_img=page.locator('#content img[src*="respiratory-tract.svg"]').first
        overview_img.scroll_into_view_if_needed()
        page.wait_for_function("Array.from(document.querySelectorAll('#content img')).some(i => i.src.includes('/Chapters/Respiratory-System/Assets/respiratory-tract.svg') && i.complete && i.naturalWidth > 0)",timeout=30000)
        print("Chapter-relative README image resolved and decoded.",flush=True)
        raw_choices="Chapters/Nursing-Foundations/MCQs/04B-Patient-Identification-and-Procedure-Safety-28-MCQs.md"
        page.goto(base+"?"+urlencode({"doc":raw_choices}))
        page.wait_for_selector("body.reader-ready")
        expect(page.locator("#content > .raw-choice-options")).to_have_count(28)
        assert page.locator("#content > .raw-choice-options").evaluate_all("""lists=>lists.every(list=>{const rows=[...list.children].map(e=>e.getBoundingClientRect());return rows.length===4&&rows.every((r,i)=>r.height>0&&(i===0||r.top>=rows[i-1].bottom-1))})"""),"Raw A–D options must be separate vertical rows"
        assert page.evaluate("""async p=>{const original=await read(p),bank=parseBank(original);return bank.items.length===28&&original.includes('A. Hospital record number')}""",raw_choices)
        expect(page.locator('.reader-chapter-context')).to_have_text('Nursing Foundations')
        page.get_by_role('button',name='Quick 5-question practice').click()
        expect(page.locator('#reader-completion')).to_be_hidden()
        expect(page.locator('.quiz-bank-progress')).to_be_hidden()
        expect(page.locator('.question-meta h3')).to_have_text('Question 1 / 5')
        star=page.get_by_role('button',name='Bookmark',exact=True)
        expect(star).to_have_text('☆')
        # The question header has a short entrance translation; wait for its actual
        # animation before measuring the same required 44px target. Fractional
        # transform geometry during animation must not weaken this assertion.
        star.evaluate("""async e=>{const meta=e.closest('.question-meta');if(!meta)throw Error('Missing question header');await Promise.allSettled(meta.getAnimations().filter(a=>a.playState==='running'||a.pending).map(a=>a.finished))}""")
        assert star.evaluate("e=>{const s=getComputedStyle(e);return parseFloat(s.width)>=44&&parseFloat(s.height)>=44}")
        assert star.bounding_box()['width']>=44 and star.bounding_box()['height']>=44
        expect(page.locator('#back-top')).to_be_hidden()
        expect(page.locator('.quiz-controls .practice-top')).to_be_visible()
        print('Compact direct 04B practice question y:',page.locator('.question-stem').bounding_box()['y'],flush=True)
        page.get_by_role('button',name='Exit learning').click()
        expect(page.locator('#reader-completion')).to_be_visible()
        expect(page.locator('.quiz-bank-progress')).to_be_visible()
        raw_mock="Chapters/Respiratory-System/Mock-Tests/Respiratory-System-Mock-04-120.md"
        page.goto(base+"?"+urlencode({"doc":raw_mock}))
        ready(page)
        expect(page.locator("#content .difficulty-label").first).to_be_visible()
        assert page.locator("#content").evaluate("""e=>[...e.querySelectorAll('p')].filter(p=>!p.closest('details')).every(p=>!/\\b(?:Question ID|Topic)\\s*:/.test(p.textContent))""")
        assert page.evaluate("""async p=>{const original=await read(p),compact=compactRawQuestionMetadata(original),a=parseBank(original).items,b=parseBank(compact).items;const refs=s=>s.match(/\\[[^\\]]+\\]\\([^)]+\\)/g)||[];return a.length===120&&b.length===a.length&&original.includes('Question ID:')&&!compact.includes('Question ID:')&&JSON.stringify(refs(original))===JSON.stringify(refs(compact))&&a.every((q,i)=>q.stem===b[i].stem&&q.key===b[i].key&&JSON.stringify(q.options)===JSON.stringify(b[i].options)&&q.explanation===b[i].explanation)}""",raw_mock)
        page.goto(base + "?" + urlencode({"doc": sample}))
        ready(page)
        expect(page.locator("#content .difficulty-label[data-level=easy]").first).to_be_visible()
        expect(page.locator("#content .difficulty-label .difficulty-icon").first).to_have_attribute("aria-hidden","true")
        expect(page.locator(".quiz-config input[type=checkbox]")).to_be_checked()
        expect(page.get_by_role("button",name="Start timed practice")).to_have_attribute("data-ui-icon","timer")
        assert page.get_by_role("button",name="Start timed practice").bounding_box()["height"]>=44
        assert page.locator("#content details").count() >= 44
        assert page.locator("#content details[open]").count() == 0
        image = page.locator('#content img[src*="airway-zones.svg"]').first
        bank_context=page.locator('.mobile-bank-context')
        expect(bank_context).not_to_have_attribute('open','')
        bank_context.locator(':scope > summary').click()
        expect(bank_context.locator(".bank-practice-table")).to_be_visible()
        expect(bank_context.locator('.bank-practice-table tr[data-reference-kind="MCQ practice video"]').first).to_be_visible()
        expect(bank_context.locator('.bank-practice-table tr[data-reference-kind="Textbook / reference"]')).to_have_count(0)
        expect(page.locator(".bank-supporting-references")).not_to_have_attribute("open","")
        assert page.locator(".bank-supporting-references").evaluate("e=>e===e.parentElement.lastElementChild")
        expect(image).to_be_visible()
        image.scroll_into_view_if_needed()
        page.wait_for_function("Array.from(document.querySelectorAll('#content img')).some(i => i.src.includes('airway-zones.svg') && i.complete && i.naturalWidth > 0)", timeout=30000)
        bank_context.locator(':scope > summary').click()
        expect(bank_context).not_to_have_attribute('open','')
        expect(page.locator(".quiz-panel")).to_contain_text("44 questions available for practice")
        expect(page.locator("#content h1").first).to_have_text("Day 1 — Respiratory Anatomy & Physiology")
        page.get_by_role("button",name="Learn with instant feedback").click()
        expect(page.locator(".question-meta .difficulty-label[data-level=easy]")).to_be_visible()
        expect(page.get_by_role("button",name="Check answer")).to_have_attribute("data-ui-icon","check")
        expect(page.locator(".original-explanation")).to_have_count(0)
        page.locator("input[name=learn-choice][value=B]").check()
        expect(page.locator(".learn-feedback")).to_have_count(0)
        page.get_by_role("button",name="Check answer").click()
        expect(page.locator(".learn-feedback")).to_contain_text("Nice work")
        expect(page.locator(".original-explanation")).to_be_visible()
        expect(page.locator(".quiz-option.correct-choice")).to_contain_text("Correct answer")
        assert page.locator(".learn-feedback").evaluate("(e)=>getComputedStyle(e).animationName")=="learning-check"
        assert page.locator(".explanation-body").text_content().strip()==page.evaluate("""async()=>{const q=parseBank(await read(SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document))).items[0];const h=document.createElement('div');h.innerHTML=DOMPurify.sanitize(marked.parse(q.explanation,{gfm:true}),{ADD_TAGS:['details','summary'],FORBID_TAGS:['style','iframe','form'],FORBID_ATTR:['style','srcset']});return h.textContent.trim()}""")
        page.get_by_role("button",name="Next question").click()
        expect(page.locator(".original-explanation")).to_have_count(0)
        key=page.evaluate("""async()=>parseBank(await read(SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document))).items[1].key""")
        wrong=next(letter for letter in "ABCD" if letter!=key)
        page.locator(f"input[name=learn-choice][value={wrong}]").check()
        page.get_by_role("button",name="Check answer").click()
        expect(page.locator(".learn-feedback")).to_contain_text("Good effort")
        page.once("dialog",lambda dialog:dialog.accept())
        page.get_by_role("button",name="Exit learning").click()
        expect(page.locator("#content")).to_be_visible()
        print("V7 untimed feedback, original explanations, correct/incorrect choice and topic title passed.",flush=True)
        # Quick practice checks only five questions, without replacing saved timed attempts.
        page.get_by_role("button",name="Quick 5-question practice").click()
        expect(page.locator(".question-meta h3")).to_have_text("Question 1 / 5")
        for j in range(5):
            page.locator("input[name=learn-choice][value=B]").check()
            page.get_by_role("button",name="Check answer").click()
            page.get_by_role("button",name="Finish learning" if j==4 else "Next question").click()
        expect(page.locator(".result-heading")).to_have_text("Quick practice complete!")
        assert page.evaluate("routineCount(loadRoutine())")==7
        assert page.evaluate("(p)=>bankProgress(loadRoutine(),p).checked",sample)==7
        page.get_by_role("button",name="Back to study material").click()
        print("Quick practice length and seven unique checked questions tracked.",flush=True)
        assert page.evaluate("p=>{const r=readQuestionTimings(p).filter(x=>x.mode==='quick');return r.length===5&&r.every(x=>Number.isFinite(x.durationMs)&&x.durationMs>=0)}",sample)

        page.locator(".quiz-config input[type=number]").fill("10")
        page.get_by_role("button", name="Start timed practice").click()
        acknowledge_exam_instructions(page)
        clock_ring=page.locator(".quiz-timer-ring")
        expect(clock_ring).to_be_visible()
        expect(clock_ring).to_have_attribute("data-urgency","normal")
        expect(clock_ring).to_have_attribute("role","timer")
        expect(clock_ring).to_have_attribute("aria-live","off")
        assert clock_ring.evaluate("e=>{const r=e.getBoundingClientRect();return Math.abs(r.width-r.height)<1&&r.width>=47&&r.width<=49&&getComputedStyle(e).backgroundImage.includes('conic-gradient')}")
        expect(page.locator("#content")).to_be_hidden()
        expect(page.locator(".original-explanation")).to_have_count(0)
        daily_before=page.evaluate("routineCount(loadRoutine())")
        page.locator(".quiz-option input[value=B]").check()
        daily_after=page.evaluate("routineCount(loadRoutine())")
        assert daily_after in [daily_before,daily_before+1]
        assert page.evaluate("()=>NursingStreak.readRecordedAnswers().length")==1
        if page.locator(".question-map").get_attribute("open") is None:
            page.locator(".question-map>summary").click()
        page.get_by_role("button",name="Next →",exact=True).click()
        expect(page.locator(".question-map")).to_have_attribute("open","")
        expect(page.locator(".question-map button[data-index='1']")).to_have_attribute("aria-current","step")
        page.get_by_role("button",name="← Previous",exact=True).click()
        expect(page.locator(".question-map")).to_have_attribute("open","")
        expect(page.locator(".quiz-option input[value=B]")).to_be_checked()
        page.get_by_role("button",name="Clear answer",exact=True).click()
        expect(page.locator(".quiz-option input[value=B]")).not_to_be_checked()
        expect(page.get_by_role("button",name="Clear answer",exact=True)).to_be_focused()
        page.locator(".quiz-option input[value=B]").check()
        assert page.evaluate("routineCount(loadRoutine())")==daily_after
        assert page.evaluate("()=>NursingStreak.readRecordedAnswers().length")==1
        page.get_by_role("button", name="Bookmark").click()
        page.get_by_role("button", name="Submit test").click()
        expect(page.get_by_role("dialog")).to_be_visible()
        page.get_by_role("button", name="Keep practising").click()
        expect(page.locator(".quiz-option input[value=B]")).to_be_checked()
        page.get_by_role("button", name="Submit test").click()
        page.get_by_role("button", name="Submit and see results").click()
        expect(page.locator(".quiz-panel [role=status]")).to_contain_text("1 correct")
        expect(page.locator(".quiz-panel [role=status]")).to_contain_text("43 skipped")
        expect(page.locator(".attempt-duration")).to_contain_text("Time taken:")
        assert page.evaluate("p=>{const h=readHistoryRows().find(r=>r.path===p&&r.mode==='timed');const a=readQuestionTimings(p).filter(r=>r.mode==='timed'&&r.attemptId.startsWith(h.id+':'));return Number.isFinite(h.elapsedMs)&&h.elapsedMs>=0&&a.length===1&&a[0].outcome==='correct'&&Number.isFinite(a[0].durationMs)}",sample)
        expect(page.locator(".result-heading")).to_be_visible()
        expect(page.locator(".result-score")).to_contain_text("1.00 / 44")
        expect(page.locator(".result-score")).to_contain_text("2.3%")
        verify_result_share(page,"Score: 1 / 44","Timed practice",native=False)
        expect(page.locator(".result-share-preview")).to_have_attribute("alt",re.compile("Accuracy 100.0%"))
        assert page.locator(".result-score strong").first.evaluate("e=>getComputedStyle(e).fontVariantNumeric.includes('tabular-nums')")
        expect(page.locator(".review-card").first.locator(".original-explanation")).to_be_visible()
        expect(page.locator(".review-card").first.locator(".answer-comparison")).to_contain_text("Your answer: B")
        expect(page.locator(".review-card").first.locator(".answer-comparison")).to_contain_text("Correct answer: B")
        expect(page.locator(".review-card").first.locator(".review-option.correct-choice")).to_contain_text("Your answer")
        # Compare the review's explanation with the exact parsed GitHub source block.
        original = page.evaluate("""async () => {
            const md = await read(SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document));
            const q = parseBank(md).items[0], holder = document.createElement('div');
            holder.innerHTML=DOMPurify.sanitize(marked.parse(q.explanation,{gfm:true}),{ADD_TAGS:['details','summary'],FORBID_TAGS:['style','iframe','form'],FORBID_ATTR:['style','srcset']});
            return holder.textContent.trim();
        }""")
        assert page.locator(".review-card").first.locator(".explanation-body").text_content().strip()==original
        page.get_by_role("button",name="Incorrect (0)").click()
        expect(page.locator(".review-range")).to_have_text("No questions in this category.")
        page.get_by_role("button",name="Unanswered (43)").click()
        expect(page.locator(".review-card").first.locator(".answer-comparison")).to_contain_text("Not answered")
        page.get_by_role("button",name="All (44)").click()
        page.get_by_role("button",name="Next review page").click()
        expect(page.locator(".review-card").first).to_contain_text("Question 9 of 44")
        page.reload()
        expect(page.locator(".result-heading")).to_be_visible(timeout=30000)
        expect(page.locator(".result-score")).to_contain_text("1.00 / 44")
        page.get_by_role("button",name="Back to study material").click()
        expect(page.locator("#content")).to_be_visible()
        expect(page.get_by_role("button",name="Review saved result")).to_be_visible()
        print("Submit dialog, score percentage, source-exact answer review, review filters, pagination and saved result reload passed.",flush=True)
        # A second attempt checks the incorrect-answer review and negative net score.
        expect(page.locator(".quiz-config input[type=checkbox]")).to_be_checked()
        page.once("dialog", lambda dialog: dialog.accept())
        page.get_by_role("button",name="Start timed practice").click()
        acknowledge_exam_instructions(page)
        page.locator(".quiz-option input[value=A]").check()
        timing=page.evaluate("p=>{const a=JSON.parse(localStorage.getItem('nursing-attempt-v1:'+p));return [a.deadline,a.durationMs,a.startedAt]}",sample)
        page.get_by_role("button",name="Save & exit").click()
        expect(page.locator(".quiz-timer-ring")).to_have_count(0)
        page.locator(".quiz-config input[type=checkbox]").uncheck()
        page.get_by_role("button",name="Resume saved attempt").click()
        expect(page.locator(".quiz-timer-ring")).to_be_visible()
        assert page.evaluate("p=>{const a=JSON.parse(localStorage.getItem('nursing-attempt-v1:'+p));return [a.deadline,a.durationMs,a.startedAt]}",sample)==timing
        expect(page.locator(".quiz-option input[value=A]")).to_be_checked()
        page.get_by_role("button",name="Submit test").click()
        page.get_by_role("button",name="Submit and see results").click()
        expect(page.locator(".result-score")).to_contain_text("-0.33 / 44")
        verify_neutral_result_theme(page)
        page.get_by_role("button",name="Incorrect (1)").click()
        expect(page.locator(".review-card")).to_have_count(1)
        expect(page.locator(".review-option.wrong-choice")).to_contain_text("Your answer")
        expect(page.locator(".review-option.correct-choice")).to_contain_text("Correct answer")
        expect(page.locator(".answer-comparison")).to_contain_text("Your answer: A")
        expect(page.locator(".answer-comparison")).to_contain_text("Correct answer: B")
        archived_scores=page.evaluate("(p)=>readHistoryRows().filter(r=>r.path===p&&r.mode==='timed').map(r=>r.score)",sample)
        assert len(archived_scores)==2 and abs(min(archived_scores)+1/3)<1e-8 and max(archived_scores)==1
        assert page.evaluate("(p)=>readHistoryRows().filter(r=>r.path===p&&r.mode==='learning').length",sample)==1
        print("Incorrect answer highlighting, negative marking, retained score history and saved attempt resume passed.",flush=True)
        # Learning mode must not replace the saved timed result.
        saved_before=page.evaluate("(p)=>localStorage.getItem('nursing-attempt-v1:'+p)",sample)
        page.get_by_role("button",name="Back to study material").click()
        page.get_by_role("button",name="Learn with instant feedback").click()
        page.locator("input[name=learn-choice][value=B]").check()
        page.get_by_role("button",name="Check answer").click()
        page.once("dialog",lambda dialog:dialog.accept())
        page.get_by_role("button",name="Exit learning").click()
        assert page.evaluate("(p)=>localStorage.getItem('nursing-attempt-v1:'+p)",sample)==saved_before
        page.once("dialog",lambda dialog:dialog.accept())
        page.get_by_role("button",name="Start timed practice").click()
        acknowledge_exam_instructions(page)
        keys=page.evaluate("""async()=>parseBank(await read(SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document))).items.map(q=>q.key)""")
        for i,key in enumerate(keys):
            page.locator(f".quiz-option input[value={key}]").check()
            assert page.locator(".original-explanation").count()==0
            assert page.locator(".learn-feedback").count()==0
            if i+1 in [11,22,33,44]:
                expect(page.locator(".practice-milestone")).to_be_visible()
                assert "correct" not in page.locator(".practice-milestone").text_content().lower()
            if i+1<len(keys):
                page.get_by_role("button",name="Next →",exact=True).click()
        expect(page.locator(".practice-milestone")).to_contain_text("All questions answered")
        page.get_by_role("button",name="Submit test").click()
        page.get_by_role("button",name="Submit and see results").click()
        expect(page.locator(".result-score")).to_contain_text("100.0%")
        assert page.locator(".result-hero").evaluate("e=>getComputedStyle(e).backgroundImage!=='none'")
        expect(page.locator(".result-celebration")).to_be_visible()
        expect(page.locator(".result-hero > .study-celebration")).to_have_attribute("aria-hidden","true")
        expect(page.locator(".result-hero > .study-confetti")).to_have_count(1)
        page.reload()
        expect(page.locator(".result-heading")).to_be_visible(timeout=30000)
        expect(page.locator(".result-celebration")).to_have_count(0)
        expect(page.locator(".result-hero > .study-confetti")).to_have_count(0)
        assert page.evaluate("""()=>{const root=document.createElement('div');root.innerHTML='<p><strong>Difficulty:</strong> 🟢 Easy · Priority: IMPORTANT</p><p>Difficulty: 🟡 Medium</p><p>Difficulty: 🔴 Difficult</p><p>Medium is a clinical term.</p>';decorateQuestionDifficulty(root);return [...root.querySelectorAll('.difficulty-label')].map(x=>x.dataset.level).join(',')==='easy,medium,difficult'&&root.querySelectorAll('.difficulty-icon i').length===9&&root.lastElementChild.textContent==='Medium is a clinical term.'&&[...root.children].map(p=>p.textContent).join('|')==='Difficulty: Easy · Priority: IMPORTANT|Difficulty: Medium|Difficulty: Difficult|Medium is a clinical term.'}""")
        assert page.evaluate("""()=>{const host=document.createElement('div'),q={extra:['**Reported exam attribution pending:** unknown','- **Source status:** verification pending [Official key](https://example.org/key.pdf)','**Year not stated**','**Reported exam:** AIIMS NORCET 2024','**Exam evidence:** Official paper confirmed','**Source:** [Official paper](https://example.org/paper.pdf)'].join('\\n')},before=q.extra,info=appendCompactQuestionTags(host,q);appendCompactQuestionSource(host,info,'Chapters/Nursing-Foundations/MCQs/fixture.md');const text=host.textContent;return info.level==='unknown'&&host.querySelectorAll('.difficulty-label').length===0&&!/Unlabelled|pending|Year not stated/i.test(text)&&!info.prompt&&/AIIMS NORCET 2024/.test(text)&&/Official paper confirmed/.test(text)&&host.querySelectorAll('a').length===2&&q.extra===before}""")
        print("V11.9 explicit difficulty metadata, accessible icons and one-shot celebration passed.",flush=True)
        print("Learning preserves saved timed result, all four progress milestones, hidden timed answers and one-time result celebration passed.",flush=True)


        page.goto(base+"?exam=nursing")
        page.reload()
        page.locator("#saved-panel > summary").click()
        expect(page.locator("#marks .saved-question-copy > a").first).to_contain_text("voice box")
        assert page.locator("#marks .saved-question-copy > a").first.evaluate("""a=>{const u=new URL(a.href);return u.searchParams.get('question')===a.textContent&&SarkariPeStudyRoutes.sourceFromURL(u)?.includes('Respiratory-System/')&&!u.pathname.includes('&')}""")
        page.locator("#marks .saved-question-copy > a").first.click()
        ready(page)
        page.goto(base+"?exam=nursing")
        history=page.locator("#test-history-panel")
        history.locator(":scope > summary").click()
        expect(history.locator(".attempt-duration").first).to_be_visible()
        history.locator(".timing-history > summary").click()
        expect(history.locator(".timing-history-row .question-time").first).to_be_visible()
        assert "questionKey=" in history.locator(".timing-history-row a").first.get_attribute("href")
        history.locator(".timing-history > summary").click()
        history.locator(":scope > summary").click()
        if page.locator("#recent-panel").get_attribute("open") is None:
            page.locator("#recent-panel > summary").click()
        expect(page.locator("#recent .recent-card").first).to_be_visible()
        expect(page.locator("#recent .recent-continue").first).to_have_text("Resume study →")
        expect(page.locator("#home .recent-labels, #home .recent-entry .study-tag, #home .recent-entry .tracked-resource-status")).to_have_count(0)
        heights=page.locator("#recent .recent-entry").evaluate_all("els=>els.map(e=>e.getBoundingClientRect().height)")
        assert max(heights)-min(heights)<=2
        no_overflow(page)
        # Actual Mermaid source, breadcrumb and source image fallback. Mermaid
        # must render from the deployed, integrity-verified same-origin runtime
        # even when the former CDN is entirely unavailable.
        blocked_mermaid_cdn = []
        def block_mermaid_cdn(route):
            blocked_mermaid_cdn.append(route.request.url)
            route.abort()
        page.route("https://cdn.jsdelivr.net/npm/mermaid@**", block_mermaid_cdn)
        flow = "Chapters/Nursing-Foundations/Concepts/01A-Nursing-Process-and-Care-Planning.md"
        page.goto(base + "?" + urlencode({"doc": flow}))
        ready(page)
        expect(page.locator("#breadcrumbs [aria-current=page]")).to_contain_text("Nursing process")
        expect(page.locator("#sections [aria-current=page]")).to_contain_text("Theory")
        expect(page.locator("#sections [aria-current=page] [data-role=theory-count]")).to_be_visible()
        expect(page.locator("#breadcrumbs a").first).to_have_text("Library")
        assert page.locator("#sections [aria-current=page]").evaluate("e=>getComputedStyle(e).overflowWrap")== "anywhere"
        assert page.locator("#content h2").first.evaluate("e=>getComputedStyle(e).overflowWrap")== "anywhere"
        expect(page.locator("#reading-chapter")).to_contain_text("Nursing Foundations")
        expect(page.locator("#reader-concept-videos")).to_have_attribute("open","")
        expect(page.locator("#reader-concept-videos .video-watch-link").first).to_be_visible()
        expect(page.locator("#sibling-nav")).to_be_visible()
        chart = page.locator(".flowchart-card").first
        chart.scroll_into_view_if_needed()
        expect(chart).to_have_attribute("data-diagram-state", "ready", timeout=90000)
        assert chart.locator(".flowchart-view img").evaluate("(i) => i.complete && i.naturalWidth > 0")
        runtime_resources = page.evaluate("""() => performance.getEntriesByType('resource')
            .map(e=>e.name).filter(url=>url.includes('/vendor/mermaid-12.3.0/'))""")
        assert any(url.endswith('/mermaid.esm.min.mjs') for url in runtime_resources), "Missing local Mermaid entry"
        assert any('/chunks/mermaid.esm.min/' in url for url in runtime_resources), "Missing local Mermaid lazy chunks"
        assert all(url.startswith(base) for url in runtime_resources), "Mermaid runtime must be same-origin"
        assert not blocked_mermaid_cdn, f"Unexpected Mermaid CDN requests: {blocked_mermaid_cdn}"
        no_overflow(page)
        # Validate all source Mermaid blocks and all staged image files, not just the sample.
        charts = json.loads((Path(tempfile.gettempdir())/"nursing-mermaid-audit.json").read_text(encoding="utf-8"))
        chart_errors = page.evaluate("""async (charts) => {
            const engine = await loadDiagramEngine(), failures = [];
            for (const item of charts) {
              try { await engine.parse(diagramSource(item.source)); }
              catch (e) { failures.push({document:item.document,error:String(e).slice(0,250)}); }
            }
            return failures;
        }""", charts)
        catalog = json.loads((site/"site-catalog.json").read_text(encoding="utf-8"))
        image_errors = page.evaluate("""async (assets) => {
            const failed = [];
            for (let i=0;i<assets.length;i+=12) {
              await Promise.all(assets.slice(i,i+12).map(path => new Promise(resolve => {
                const img = new Image();img.onload=()=>resolve();img.onerror=()=>{failed.push(path);resolve()};
                img.src='./media-cache/'+encodeRepoPath(path);
              })));
            }
            return failed;
        }""", catalog["assets"])
        report_path=site/"source-audit.json"
        report=json.loads(report_path.read_text(encoding="utf-8"))
        report.update({"mermaid_parse_failures":chart_errors,"image_decode_failures":image_errors,"mermaid_blocks_parsed":len(charts),"image_assets_decoded":len(catalog["assets"])})
        report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        print(f"VISUAL AUDIT: {len(charts)} Mermaid blocks parsed ({len(chart_errors)} failed), {len(catalog['assets'])} image assets decoded ({len(image_errors)} failed).",flush=True)
        for issue in (chart_errors+image_errors)[:15]: print("VISUAL SOURCE ISSUE:",issue,flush=True)
        page.route("https://raw.githubusercontent.com/**/airway-zones.svg", lambda route: route.abort())
        page.goto(base + "?" + urlencode({"doc": sample}))
        ready(page)
        fallback = page.locator('img[src*="airway-zones.svg"]').first
        fallback_context=page.locator('.mobile-bank-context')
        expect(fallback_context).not_to_have_attribute('open','')
        fallback_context.locator(':scope > summary').click()
        expect(fallback).to_be_visible()
        fallback.scroll_into_view_if_needed()
        page.wait_for_function("Array.from(document.querySelectorAll('#content img')).some(i => i.src.includes('media-cache') && i.src.includes('airway-zones.svg') && i.complete && i.naturalWidth > 0)", timeout=30000)
        page.unroute("https://raw.githubusercontent.com/**/airway-zones.svg")
        page.route("https://api.github.com/repos/**/contents/**", lambda route: route.abort())
        page.goto(base + "?" + urlencode({"doc":"Chapters/Nursing-Foundations/Concepts/"}))
        ready(page)
        notes=page.locator("#reader-theory-notes")
        expect(notes).not_to_have_attribute("open","")
        expect(page.locator(".file-card").first).to_be_hidden()
        assert page.locator(".reader-head").bounding_box()["height"]<370
        videos=page.locator("#reader-concept-videos")
        expect(videos).to_have_attribute("open","")
        expect(videos.locator(".video-watch-link").first).to_be_visible()
        verify_video_row_geometry(videos.locator(".progress-video-item").first)
        notes.locator(":scope > summary").click()
        expect(page.locator(".file-card").first).to_be_visible()
        assert page.locator(".file-card:has(>.resource-question-count)").first.evaluate("e=>e.querySelector(':scope > div').getBoundingClientRect().width>e.getBoundingClientRect().width*.55")
        notes.locator(":scope > summary").click()
        expect(page.locator(".file-card").first).to_be_hidden()
        videos.locator(":scope > summary").click()
        expect(videos.locator(".video-watch-link").first).to_be_hidden()
        videos.locator(":scope > summary").click()
        expect(page.locator("#sections [aria-current=page]")).to_contain_text("Theory")
        expect(page.locator("#sections [aria-current=page] [data-role=theory-count]")).to_be_visible()
        page.unroute("https://api.github.com/repos/**/contents/**")
        print("Breadcrumb, active section, real Mermaid flowchart and image fallback passed.", flush=True)
        page.goto(base+"?"+urlencode({"doc":"Chapters/Respiratory-System/Concepts/"}))
        ready(page)
        verify_compact_theory_card(page)
        no_overflow(page)
        # Exact reported Anatomy folder and chapter practice setup geometry.
        for folder in ("MCQs","Mock-Tests"):
            page.goto(base + "?" + urlencode({"doc":"Chapters/Anatomy-and-Physiology/"+folder+"/"}))
            ready(page)
            if folder=="MCQs":
                collection=page.locator("#unified-mcq")
                expect(collection.locator(".unified-pyq-card[data-mode=interactive]").first).to_be_visible()
                expect(page.locator("#focus-study")).to_be_hidden()
                focus=collection.locator(".collection-reader-toolbar button[aria-pressed]")
                expect(focus).to_have_count(1)
                focus.click()
                expect(page.locator("#focus-study")).to_have_attribute("aria-pressed","true")
                focus.click()
                expect(page.locator("#focus-study")).to_have_attribute("aria-pressed","false")
                assert collection.locator(".unified-pyq-card").count()<=12
                expect(collection.locator(".unified-mcq-resources")).not_to_have_attribute("open","")
                collection.locator(".unified-mcq-resources > summary").click()
            expect(page.locator(".file-card").first).to_be_visible()
            assert page.locator(".reader-head").bounding_box()["height"]<265
            assert page.locator("#resource-subtitle").evaluate("e=>!e.textContent.includes('Resource collection')")
            no_overflow(page)
        # Readable chapter mock paths are launch aliases, not new banks.
        with browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,reduced_motion="reduce") as short_ctx:
            short_page=short_ctx.new_page()
            short_manifest=json.loads((site/"native-nursing-study-routes.json").read_text(encoding="utf-8"))["routes"]
            short_source="Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-01-120-v2.md"
            original_source=short_source.replace("-v2.md",".md")
            short_route="/nursing/anatomy-and-physiology/mock-tests/mock-01/"
            old_hash=next(r for r,p in short_manifest.items() if p==short_source and "/study/" in r)
            archive_hash=next(r for r,p in short_manifest.items() if p==original_source and "/study/" in r)
            folder_route=next(r for r,p in short_manifest.items() if p=="Chapters/Anatomy-and-Physiology/Mock-Tests/")
            assert short_manifest[short_route]==short_source and old_hash!=archive_hash
            short_page.goto(base+folder_route.lstrip("/"),wait_until="domcontentloaded")
            ready(short_page)
            href=short_page.locator("a[href='./"+short_route.lstrip("/")+"']:visible").first
            expect(href).to_be_visible(timeout=30000)
            before=short_page.evaluate("()=>Object.fromEntries(Object.entries(localStorage).filter(([k])=>/attempt|answer|completion|routine|history|bookmark/i.test(k)))")
            href.click()
            expect(short_page.locator(".practice-start-actions button").first).to_be_visible(timeout=30000)
            assert short_page.url.endswith(short_route)
            assert short_page.evaluate("()=>SarkariPeStudyRoutes.nativeSourceFromDocument(new URL(location.href),document)")==short_source
            short_page.reload(wait_until="domcontentloaded")
            expect(short_page.locator(".practice-start-actions button").first).to_be_visible(timeout=30000)
            assert short_page.url.endswith(short_route)
            short_page.go_back(wait_until="domcontentloaded")
            ready(short_page)
            assert short_page.url.endswith(folder_route)
            short_page.goto(base+old_hash.lstrip("/"),wait_until="domcontentloaded")
            expect(short_page.locator(".practice-start-actions button").first).to_be_visible(timeout=30000)
            assert short_page.url.endswith(short_route),short_page.url
            # A stale/missing current manifest is not permission to redirect a
            # retained hash. The old exact reader must still be usable.
            alias_mask="**/native-nursing-study-routes.json"
            for bad_manifest in (None,{"schema":1,"routes":{old_hash:short_source,short_route:original_source}}):
                def reject_alias(route):
                    if bad_manifest is None: route.fulfill(status=404,body="Missing")
                    else: route.fulfill(status=200,content_type="application/json",body=json.dumps(bad_manifest))
                short_page.route(alias_mask,reject_alias)
                short_page.goto(base+old_hash.lstrip("/")+"?section=1#old-link",wait_until="domcontentloaded")
                expect(short_page.locator(".practice-start-actions button").first).to_be_visible(timeout=30000)
                assert short_page.url.endswith(old_hash+"?section=1#old-link"),short_page.url
                assert short_page.evaluate("()=>SarkariPeStudyRoutes.nativeSourceFromDocument(new URL(location.href),document)")==short_source
                short_page.unroute(alias_mask,reject_alias)
            short_page.goto(base+archive_hash.lstrip("/"),wait_until="domcontentloaded")
            ready(short_page)
            assert short_page.url.endswith(archive_hash) and short_page.evaluate("()=>SarkariPeStudyRoutes.nativeSourceFromDocument(new URL(location.href),document)")==original_source
            after=short_page.evaluate("()=>Object.fromEntries(Object.entries(localStorage).filter(([k])=>/attempt|answer|completion|routine|history|bookmark/i.test(k)))")
            assert before==after,(before,after)
            print("Readable chapter mock aliases, refresh/Back, old archive and no attempt mutation passed.",flush=True)
        page.goto(base+"?"+urlencode({"doc":"Chapters/Anatomy-and-Physiology/Mock-Tests/Anatomy-and-Physiology-Mock-01-120-v2.md"}))
        ready(page)
        expect(page.locator(".practice-start-actions button").first).to_be_visible()
        page.locator("#focus-study").click()
        expect(page.locator("#focus-study")).to_have_attribute("aria-pressed","true")
        expect(page.locator("#reader-sections-panel")).to_be_hidden()
        expect(page.locator(".practice-intro .practice-topic")).to_have_count(0)
        expect(page.locator("#reader-completion .reader-progress-summary")).to_be_hidden()
        expect(page.locator("#reader-completion input")).to_be_visible()
        expect(page.locator(".practice-intro .study-mode-guide")).to_contain_text("Timed practice uses the full bank")
        assert page.locator(".practice-intro").bounding_box()["height"]<120
        print("Focused setup header/intro heights",page.locator(".reader-head").bounding_box()["height"],page.locator(".practice-intro").bounding_box()["height"],flush=True)
        assert page.locator(".quiz-panel").evaluate("e=>Math.abs(e.getBoundingClientRect().left-document.querySelector('.reader-head').getBoundingClientRect().left)<2")
        assert page.locator(".practice-start-actions button").first.bounding_box()["height"]>=44
        page.locator("#focus-study").click()
        expect(page.locator("#focus-study")).to_have_attribute("aria-pressed","false")
        no_overflow(page)
        print("Compact Anatomy chapter folders and aligned focus setup passed.",flush=True)
        desktop.close()
        for width, height in [(320, 720), (360, 800), (390, 844), (430, 932), (768, 1024), (844, 390)]:
            ctx = browser.new_context(viewport={"width": width, "height": height}, is_mobile=True, has_touch=True, reduced_motion="reduce" if width==360 else "no-preference")
            mobile = ctx.new_page()
            mobile.goto(base+"?exam=nursing")
            expect(mobile.locator("#daily-study .daily-action").first).to_be_visible(timeout=30000)
            if width==390:
                verify_compact_challenges(mobile)
                # Exact mobile Resume geometry that failed on deployed 12/26 build.
                restore_last=mobile.evaluate("()=>localStorage.getItem('nursing-last')")
                mobile.evaluate("()=>localStorage.setItem('nursing-last','Chapters/Respiratory-System/README.md')")
                mobile.goto(base+"?resume=1")
                expect(mobile.locator("#recent .recent-card").first).to_be_visible(timeout=30000)
                assert mobile.locator("#recent .recent-card").first.evaluate("e=>e.getBoundingClientRect().height<=170 && e.scrollWidth<=e.clientWidth+2"), "Mobile Resume card should fit its compact row"
                expect(mobile.locator("#recent .resource-question-count")).to_have_count(0)
                expect(mobile.locator("#recent .recent-continue").first).to_have_text("→")
                expect(mobile.locator("#recent .resume-scope-meta:visible")).to_have_count(0)
                assert mobile.locator("#recent .recent-card").first.evaluate("""e=>{const a=e.querySelector(".recent-continue").getBoundingClientRect(),t=e.querySelector(".recent-title").getBoundingClientRect();return a.left>=t.right-2&&e.getBoundingClientRect().height<=105}"""), "Resume arrow should sit alongside the title on mobile"
                no_overflow(mobile)
                mobile.goto(base+"?"+urlencode({"doc":"Chapters/Anatomy-and-Physiology/Mock-Tests/"}))
                ready(mobile)
                expect(mobile.locator(".file-card").first).to_be_visible()
                no_overflow(mobile)
                mobile.goto(base+"?"+urlencode({"doc":"Chapters/Respiratory-System/Concepts/"}))
                ready(mobile)
                verify_compact_theory_card(mobile)
                expect(mobile.locator("#reader-concept-videos")).to_have_attribute("open","")
                verify_video_row_geometry(mobile.locator("#reader-concept-videos .progress-video-item").first)
                no_overflow(mobile)
                mobile.locator("#reader-concept-videos > summary").tap()
                no_overflow(mobile)
                mobile.evaluate("v=>{if(v===null)localStorage.removeItem('nursing-last');else localStorage.setItem('nursing-last',v)}",restore_last)
                mobile.goto(base+"?exam=nursing")
                expect(mobile.locator("#daily-study .daily-action").first).to_be_visible(timeout=30000)
            verify_daily_palette(mobile)
            assert mobile.locator(".hero-copy").evaluate("e=>getComputedStyle(e).animationName==='none'")
            assert mobile.locator("#theme").evaluate("e=>getComputedStyle(e).webkitTapHighlightColor==='rgba(0, 0, 0, 0)'")
            assert mobile.locator(".topbar nav > a, .topbar nav > details > summary").all_text_contents() == (["Home", "Library", "Mock series", "My Progress", "Metrics", "More"] if width <= 700 else ["Home", "Library", "Mock series", "My Progress", "Metrics", "Saved", "Resume"])
            expect(mobile.locator(".hero-mock-series")).to_be_visible()
            assert mobile.locator(".hero-mock-series").bounding_box()["height"] >= 44
            expect(mobile.locator("#home-question-inventory")).to_have_count(0)
            expect(mobile.locator("#library")).to_be_hidden()
            expect(mobile.locator("#home #library")).to_have_count(0)
            expect(mobile.locator("#chapters .chapter")).to_have_count(0)
            for panel_id in ("#recent-panel","#daily-panel","#performance-panel"):
                expect(mobile.locator(panel_id)).to_have_attribute("open","")
            for panel_id in ("#video-resume-panel","#saved-panel"):
                expect(mobile.locator(panel_id)).not_to_have_attribute("open","")
                expect(mobile.locator(panel_id+" > .study-panel-body")).to_be_hidden()
            no_overflow(mobile)
            if width<=600:
                expect(mobile.locator("#library-overview")).to_be_hidden()
                expect(mobile.locator("#performance-panel")).to_have_attribute("open","")
                expect(mobile.locator(".performance-period")).to_have_count(3)
                verify_ambient_cards(mobile,".performance-period",3)
                assert mobile.locator(".performance-period").evaluate_all("""cards=>{const labels=['Accuracy','Correct','Incorrect','Unanswered'];const rows=cards.map(c=>[...c.querySelectorAll('.period-badge')]);return cards.length===3&&rows.every(r=>r.map(x=>x.querySelector('.period-badge-label').textContent).join('|')===labels.join('|'))&&rows[0].every((x,i)=>rows.every(r=>Math.abs(r[i].getBoundingClientRect().top-x.getBoundingClientRect().top)<2&&Math.abs(r[i].getBoundingClientRect().height-x.getBoundingClientRect().height)<2&&getComputedStyle(r[i]).backgroundColor===getComputedStyle(x).backgroundColor))}""")
                expect(mobile.locator(".performance-detail")).to_have_count(0)
                print(f"V11.7 measured narrow hero at {width}: {mobile.locator('.hero').bounding_box()['height']:.1f}px",flush=True)
                assert mobile.locator(".hero").bounding_box()["height"]<=300
                assert mobile.locator(".hero-actions .cta").bounding_box()["height"]>=43
                assert mobile.locator(".hero-secondary").bounding_box()["height"]>=43
                assert mobile.locator("#performance-panel").bounding_box()["y"]>mobile.locator("#daily-study").bounding_box()["y"]
                assert mobile.evaluate("()=>{const a=document.querySelector('#performance-panel'),b=document.querySelector('#daily-panel'),w=document.querySelector('#weak-topics-panel'),h=document.querySelector('#test-history-panel');return b.nextElementSibling===a&&!!(a.compareDocumentPosition(w)&Node.DOCUMENT_POSITION_FOLLOWING)&&!!(w.compareDocumentPosition(h)&Node.DOCUMENT_POSITION_FOLLOWING)}")
                assert mobile.locator(".daily-milestones").evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(' ').length")==2
                expect(mobile.locator(".daily-week-details")).to_have_attribute("open","")
                expect(mobile.locator(".study-day.today")).to_be_visible()
                expect(mobile.locator(".week-highlights .week-highlight")).to_have_count(3)
                verify_ambient_cards(mobile,".week-highlights .week-highlight",3)
                expect(mobile.locator(".week-summary-title")).to_have_text("Last 7 days")
                expect(mobile.locator(".week-summary-days")).to_contain_text("/ 7 days studied")
                expect(mobile.locator(".week-summary-count")).to_contain_text("MCQs studied")
                period_height=mobile.locator(".performance-periods").bounding_box()["height"]
                print("V12.10 measured performance grid height:",period_height,mobile.locator(".performance-period").evaluate_all("els=>els.map(e=>({height:e.getBoundingClientRect().height,width:e.getBoundingClientRect().width,display:getComputedStyle(e).display,badges:[...e.querySelectorAll('.period-badge')].map(b=>({height:b.getBoundingClientRect().height,text:b.innerText}))}))"),flush=True)
                assert period_height<=280, f"Performance grid height {period_height} exceeds 280px"
                assert mobile.locator("#home-performance").evaluate("e=>!e.innerText.toLowerCase().includes('graded')")
                assert mobile.locator(".daily-week-details").evaluate("e=>!e.innerText.toLowerCase().includes('graded') && e.scrollWidth<=e.clientWidth+2")
                expect(mobile.locator(".study-day.no-activity .week-idle-label").first).to_be_visible()
                expect(mobile.locator(".study-day.today .week-outcome")).to_have_count(4)
                mobile.locator(".daily-week-details>summary").tap()
                expect(mobile.locator(".study-day.today")).to_be_hidden()
                mobile.locator(".daily-week-details>summary").tap()
                expect(mobile.locator(".study-day.today")).to_be_visible()
                mobile.locator("#performance-panel>summary").tap()
                expect(mobile.locator("#home-performance")).not_to_be_visible()
                mobile.locator("#performance-panel>summary").tap()
                expect(mobile.locator("#home-performance")).to_be_visible()
                print(f"V11.7 compact mobile {width}: hero {mobile.locator('.hero').bounding_box()['height']:.0f}px, inventory {mobile.locator('#performance-panel').bounding_box()['height']:.0f}px.",flush=True)
                expect(mobile.locator(".studio-nav > #master-series-nav")).to_be_visible()
                assert mobile.locator(".studio-nav > #master-series-nav").bounding_box()["width"]>=44
                expect(mobile.locator(".nav-more-links #master-series-nav")).to_have_count(0)
                expect(mobile.locator("#nav-more")).not_to_have_attribute("open","")
                mobile.locator("#nav-more>summary").tap()
                expect(mobile.locator("#saved-link")).to_be_visible()
                mobile.locator("#nav-more>summary").tap()
                expect(mobile.locator("#saved-link")).not_to_be_visible()
                assert mobile.locator("#library-link").bounding_box()["height"]>=43
                assert mobile.locator(".topbar").bounding_box()["height"]<=120
                assert mobile.locator(".studio-nav").bounding_box()["y"] >= height-90
                bar=mobile.locator(".topbar").bounding_box()
                for selector in (".studio-brand",".studio-find","#theme"):
                    box=mobile.locator(selector).bounding_box()
                    assert bar["y"] <= box["y"] and box["y"]+box["height"] <= bar["y"]+bar["height"]+1

                if width in (320,390):
                    mobile.locator(".studio-find").tap()
                    expect(mobile.locator(".studio-search-dialog")).to_be_visible()
                    assert mobile.locator(".studio-search-dialog").bounding_box()["width"]<=width-19
                    search_row=mobile.locator(".studio-search-results a").first
                    search_box=search_row.bounding_box()
                    assert search_box["height"]>=44, (width,search_box,search_row.evaluate("e=>({height:getComputedStyle(e).height,minHeight:getComputedStyle(e).minHeight,transform:getComputedStyle(e.closest(\'.studio-search-body\')).transform})"))
                    assert mobile.locator(".studio-search-box button").bounding_box()["height"]>=44
                    mobile.keyboard.press("Escape")
                    expect(mobile.locator(".studio-search-dialog")).to_be_hidden()
                    expect(mobile.locator(".studio-find")).to_be_focused()
                mobile.locator("#nav-more>summary").tap()
                mobile.keyboard.press("Escape")
                expect(mobile.locator("#saved-link")).not_to_be_visible()
                if width==360:
                    assert mobile.locator(".hero-copy").evaluate("e=>getComputedStyle(e).animationName")== "none"
                mobile.evaluate("window.scrollTo(0,500)")
                assert abs(mobile.locator(".topbar").bounding_box()["y"])<=2
            if width<=600:
                for target in ("#daily-panel","#recent-panel","#saved-panel"):
                    panel=mobile.locator(target)
                    was_open=panel.get_attribute("open") is not None
                    panel.locator(":scope > summary").tap()
                    assert (panel.get_attribute("open") is not None)!=was_open
                    panel.locator(":scope > summary").tap()
            mobile.locator("#library-link").tap()
            expect(mobile.locator("#chapters .chapter").first).to_be_visible(timeout=30000)
            expect(mobile.locator("#home")).to_be_hidden()
            expect(mobile.locator("#library #library-overview")).to_be_visible()
            expect(mobile.locator("#mcq-total")).to_have_text(total_label)
            for kind in kinds:
                expect(mobile.locator("#question-count-"+kind)).to_have_text(mobile.evaluate("(n)=>n.toLocaleString('en-IN')",totals[kind]))
            if width<=600:
                assert mobile.locator(".stats").bounding_box()["height"]<=255
            expect(mobile.locator("#library-link")).to_have_attribute("aria-current","page")
            assert __import__("urllib.parse",fromlist=["urlsplit"]).urlsplit(mobile.url).path.endswith("/nursing/")
            if width<=600:
                expect(mobile.locator("#library-filters")).to_be_hidden()
                assert mobile.locator(".library-toolbar").bounding_box()["height"]<=60
                mobile.locator("#library-panel-toggle").tap()
                expect(mobile.locator("#library-results")).to_be_hidden()
                mobile.locator("#library-search-toggle").tap()
                expect(mobile.locator("#library-results")).to_be_visible()
                expect(mobile.locator("#library-filters")).to_be_visible()
                assert mobile.locator("#library-search-toggle").bounding_box()["height"]>=44
                assert mobile.locator("#library-search-toggle").evaluate("e=>Math.abs(e.getBoundingClientRect().top-document.querySelector('#library-panel-toggle').getBoundingClientRect().top)<1")
                print(f"V12 compact mobile library and independent panels passed at {width}x{height}.",flush=True)
            assert mobile.locator("#library .library-toolbar").evaluate("e=>{const pad=parseFloat(getComputedStyle(e).paddingLeft);return pad>=12&&Math.abs(e.querySelector('h1').getBoundingClientRect().left-e.getBoundingClientRect().left-pad)<2}")
            assert mobile.locator("#library .library-toolbar .panel-icon").evaluate_all("els=>els.every(e=>e.getBoundingClientRect().width>=44&&e.getBoundingClientRect().height>=44)")
            toolbar=mobile.locator("#library-results .library-results-toolbar")
            expect(toolbar.locator("#count")).to_be_visible()
            expect(toolbar.locator("#master-series-entry")).to_be_visible()
            assert toolbar.evaluate("""e=>{const r=e.getBoundingClientRect(),h=e.querySelector('h2').getBoundingClientRect(),c=e.querySelector('#count').getBoundingClientRect(),a=e.querySelector('#master-series-entry').getBoundingClientRect();return [h,c,a].every(b=>b.left>=r.left-1&&b.right<=r.right+1)&&r.height<=160&&a.height>=44}"""), "Compact library results controls must remain visible and contained on mobile"
            print(f"V12.5 separate Library and expanded Home passed at {width}x{height}.",flush=True)
            if mobile.locator("#library-filters").is_hidden():
                mobile.locator("#library-search-toggle").tap()
            expect(mobile.locator(".chapter-card-details[open]")).to_have_count(0)
            mobile.locator("#search").fill("Respiratory")
            expect(mobile.locator("#chapters .chapter")).to_have_count(1)
            group=mobile.locator(".study-area-panel").first
            group.locator(":scope > summary").tap()
            expect(group.locator(".chapter-grid")).to_be_hidden()
            group.locator(":scope > summary").tap()
            card=mobile.locator(".chapter-card-details").first
            shortcuts=mobile.locator(".primary-chapter-links a")
            expect(mobile.locator(".chapter-card .chapter .resource-question-count")).to_have_count(0)
            expect(shortcuts).to_have_count(4)
            header=mobile.locator(".chapter-card .chapter")
            assert header.bounding_box()["height"]<=85
            print(f"Single chapter inventory {width}x{height} header {header.bounding_box()['height']:.1f}px; four direct tiles, no header counts.",flush=True)
            for shortcut in shortcuts.all():
                expect(shortcut).to_be_visible()
                assert shortcut.bounding_box()["height"]>=43
                if width<=700:
                    assert shortcut.evaluate("e=>parseFloat(getComputedStyle(e).fontSize)>=13")
            expect(card.locator(".chapter-links")).to_be_hidden()
            card.locator(":scope > summary").tap()
            expect(card.locator(".chapter-links")).to_be_visible()
            assert mobile.locator(".chapter-card-progress>a").first.bounding_box()["height"]>=43
            assert mobile.locator(".chapter-card-progress").first.bounding_box()["height"]<=100
            mobile_theme=mobile.locator("#theme .theme-preset-trigger")
            mobile_menu=mobile.locator("#theme .theme-preset-menu")
            expect(mobile_theme).to_have_count(1)
            assert mobile_theme.bounding_box()["height"]>=44
            mobile_theme.tap()
            expect(mobile_menu).to_be_visible()
            option=mobile_menu.locator('[data-theme-option="forest"]')
            assert option.bounding_box()["height"]>=44
            option.tap()
            expect(mobile_menu).to_be_hidden()
            expect(mobile.locator("html")).to_have_attribute("data-theme-preset","forest")
            assert mobile.locator("#library-link").evaluate("e=>getComputedStyle(e).backgroundColor")=="rgb(48, 78, 61)"
            assert mobile.locator("#library-link").evaluate("e=>getComputedStyle(e).color")=="rgb(160, 225, 188)"
            theme = mobile.locator("html").get_attribute("data-theme")
            mobile.reload()
            expect(mobile.locator("#chapters .chapter").first).to_be_visible(timeout=30000)
            assert mobile.locator("html").get_attribute("data-theme") == theme
            expect(mobile.locator("#theme .theme-preset-trigger")).to_be_visible()
            assert mobile.evaluate("SarkariPeThemes.get().preference")=="forest"
            expect(mobile.locator("html")).to_have_attribute("data-theme-preset","forest")
            mobile.locator("#theme .theme-preset-trigger").tap()
            expect(mobile.locator('#theme .theme-preset-menu [data-theme-option="forest"]')).to_have_attribute("aria-checked","true")
            mobile.keyboard.press("Escape")
            expect(mobile.locator("#theme .theme-preset-menu")).to_be_hidden()
            mobile.locator("#theme .theme-preset-trigger").tap()
            ember_option=mobile.locator('#theme .theme-preset-menu [data-theme-option="ember"]')
            assert ember_option.bounding_box()["height"]>=44
            ember_option.tap()
            expect(mobile.locator("html")).to_have_attribute("data-theme-preset","ember")
            expect(mobile.locator("html")).to_have_attribute("data-theme","dark")
            assert mobile.locator("#library-link").evaluate("e=>getComputedStyle(e).backgroundColor")=="rgb(63, 42, 32)"
            assert mobile.locator("#library-link").evaluate("e=>getComputedStyle(e).color")=="rgb(255, 175, 117)"
            mobile.reload()
            expect(mobile.locator("#chapters .chapter").first).to_be_visible(timeout=30000)
            expect(mobile.locator("html")).to_have_attribute("data-theme-preset","ember")
            assert mobile.evaluate("SarkariPeThemes.get().preference")=="ember"
            mobile.locator("#theme .theme-preset-trigger").tap()
            expect(mobile.locator('#theme .theme-preset-menu [data-theme-option="ember"]')).to_have_attribute("aria-checked","true")
            mobile.locator('#theme .theme-preset-menu [data-theme-option="forest"]').tap()
            expect(mobile.locator("html")).to_have_attribute("data-theme-preset","forest")
            no_overflow(mobile)
            mobile.goto(base + "?" + urlencode({"doc": sample}))
            ready(mobile)
            no_overflow(mobile)
            expect(mobile.locator("#sections [aria-current=page]")).to_contain_text("MCQs")
            assert mobile.locator("#sections [aria-current=page]").evaluate("e=>getComputedStyle(e).backgroundColor")=="rgb(48, 78, 61)"
            assert mobile.locator("#sections [aria-current=page]").evaluate("e=>getComputedStyle(e).color")=="rgb(160, 225, 188)"
            if width<=600:
                panels=("#reader-sections-panel","#reader-outline-panel","#reading-tools-panel")
                for i,panel_id in enumerate(panels):
                    icon=mobile.locator(f"#reader-panel-toggle-{i}")
                    panel=mobile.locator(panel_id)
                    expect(icon).to_have_attribute("aria-expanded","false")
                    expect(panel).to_be_hidden()
                    assert icon.bounding_box()["height"]>=44
                    icon.tap()
                    expect(icon).to_have_attribute("aria-expanded","true")
                    expect(panel).to_be_visible()
                    if i==0:
                        expect(mobile.locator("#breadcrumbs [aria-current=page]")).to_be_visible()
                        assert mobile.locator("#sections a").first.bounding_box()["height"]>=44
                    if i==2:
                        expect(mobile.locator("#toggle")).to_be_visible()
                        assert mobile.locator("#toggle").bounding_box()["height"]>=43
                        mobile.locator("#reading-size").select_option("large")
                        expect(mobile.locator("body")).to_have_attribute("data-reading-size","large")
                        mobile.locator("#reading-size").select_option("normal")
                    no_overflow(mobile)
                    icon.tap()
                    expect(panel).to_be_hidden()
                mobile.locator("#focus-study").tap()
                expect(mobile.locator("#focus-study")).to_have_attribute("aria-pressed","true")
                expect(mobile.locator("#reader-panel-toggle-0")).to_be_hidden()
                mobile.locator("#focus-study").tap()
                expect(mobile.locator("#focus-study")).to_have_attribute("aria-pressed","false")
                mobile.reload()
                ready(mobile)
                for panel_id in panels:
                    expect(mobile.locator(panel_id)).to_be_hidden()
                expect(mobile.locator(".practice-intro")).to_be_hidden()
                expect(mobile.locator(".mobile-bank-context")).not_to_have_attribute("open","")
                first_question=mobile.locator(".mobile-bank-context + h3")
                expect(first_question).to_be_visible()
                assert first_question.bounding_box()["y"]<height, "First MCQ must start in the initial viewport"
                mobile.locator(".mobile-bank-context > summary").tap()
                expect(mobile.locator(".mobile-bank-context h1")).to_be_visible()
                expect(mobile.locator(".bank-practice-table")).to_be_visible()
                expect(mobile.locator(".bank-practice-table a").first).to_be_visible()
                expect(mobile.locator(".bank-support-table")).to_be_hidden()
                assert mobile.locator(".bank-supporting-references").evaluate("e=>e===e.parentElement.lastElementChild")
                mobile.locator(".mobile-bank-context > summary").tap()
                mobile.locator("#reader-panel-toggle-1").tap()
                mobile.keyboard.press("Escape")
                expect(mobile.locator("#reader-outline-panel")).to_be_hidden()
                no_overflow(mobile)
            else:
                expect(mobile.locator("#breadcrumbs [aria-current=page]")).to_be_visible()
                for panel_id,inside in (("#reader-sections-panel","#sections"),("#reading-tools-panel","#toggle")):
                    panel=mobile.locator(panel_id)
                    summary=panel.locator(":scope > summary")
                    assert summary.bounding_box()["height"]>=44
                    expect(mobile.locator(inside)).to_be_visible()
                    summary.tap()
                    expect(mobile.locator(inside)).to_be_hidden()
                    summary.tap()
                    expect(mobile.locator(inside)).to_be_visible()
                expect(mobile.locator(".practice-intro")).to_be_visible()
            print(f"V12.3 reader controls and compact practice passed at {width}x{height}.",flush=True)
            mobile.clock.install()
            mobile.locator(".quiz-config input[type=number]").fill("1")
            assert mobile.get_by_role("button", name="Start timed practice").evaluate("e=>getComputedStyle(e).backgroundColor")=="rgb(160, 225, 188)"
            mobile.get_by_role("button", name="Start timed practice").tap()
            acknowledge_exam_instructions(mobile)
            ring=mobile.locator(".quiz-timer-ring")
            expect(ring).to_be_visible()
            expect(ring).to_have_attribute("data-urgency","critical")
            assert ring.evaluate("e=>{const r=e.getBoundingClientRect();return Math.abs(r.width-r.height)<1&&r.width>=47&&r.width<=49}")
            assert mobile.locator(".quiz-option").first.bounding_box()["height"] >= 51
            assert mobile.locator(".quiz-option").first.evaluate("e=>parseFloat(getComputedStyle(e).lineHeight)/parseFloat(getComputedStyle(e).fontSize)>=1.5")
            no_overflow(mobile)
            mobile.clock.fast_forward(30000)
            assert ring.evaluate("e=>{const n=parseFloat(e.style.getPropertyValue('--timer-fill'));return n>=45&&n<=55}")
            assert mobile.evaluate("p=>{const a=JSON.parse(localStorage.getItem('nursing-attempt-v1:'+p)),clock=timedClock(a.deadline,a.durationMs),t=document.querySelector('.quiz-timer-digits').textContent.split(':').map(Number);return Math.abs(t[0]*60+t[1]-clock.seconds)<=1}",sample)
            mobile.clock.fast_forward(31000)
            expect(mobile.locator(".quiz-timer-ring")).to_have_count(0)
            expect(mobile.locator(".quiz-panel [role=status]")).to_contain_text("44 skipped")
            assert mobile.evaluate("p=>{const h=readHistoryRows().find(r=>r.path===p&&r.mode==='timed');return h.elapsedMs===60000&&!readQuestionTimings(p).some(r=>r.attemptId.startsWith(h.id+':'))}",sample)
            assert mobile.evaluate("()=>performanceStudyStats(loadRoutine()).daily.unanswered")==44
            assert mobile.evaluate("()=>performanceStudyStats(loadRoutine()).daily.solved")==0
            expect(mobile.locator(".result-heading")).to_be_visible()
            expect(mobile.locator(".result-score")).to_contain_text("0.0%")
            if width<=600:
                verify_neutral_result_theme(mobile)
                assert mobile.locator(".result-hero").evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(' ').length")==1
            expect(mobile.locator(".review-card").first.locator(".original-explanation")).to_be_visible()
            no_overflow(mobile)
            if width <= 900:
                mobile.goto(base+"?metrics=1&chapter=Nursing-Foundations")
                expect(mobile.locator("#metrics-personal .history-month")).to_have_count(12)
                expect(mobile.locator("#metrics-link")).to_have_attribute("aria-current","page")
                assert mobile.locator("#metrics-link").evaluate("e=>getComputedStyle(e).backgroundColor")=="rgb(48, 78, 61)"
                assert mobile.locator("#metrics .metric-tile").first.evaluate("e=>getComputedStyle(e).backgroundColor")=="rgb(29, 51, 41)"
                expect(mobile.locator("#metrics-personal .history-period")).to_have_count(3)
                no_overflow(mobile)
                expect(mobile.locator(".metric-chapter")).to_have_count(0)
                expect(mobile.locator("#metrics-list")).to_have_count(0)
                expect(mobile.locator("#metrics-totals .metric-tile")).to_have_count(5)
                verify_ambient_cards(mobile,"#metrics-totals .metric-tile",5)
                verify_mission_goal(mobile,inventory_at_start)
                verify_master_series(mobile,inventory_at_start)
                no_overflow(mobile)
                expect(mobile.locator("#metrics-filter-panel")).to_be_hidden()
                icon=mobile.locator("#metrics-filter-toggle")
                expect(icon).to_have_attribute("aria-expanded","false")
                assert icon.bounding_box()["height"]>=44
                icon.tap()
                expect(mobile.locator("#metrics-filter-panel")).to_be_visible()
                assert mobile.locator("#metrics-chapter").bounding_box()["height"]>=43
                mobile.locator("#metrics-chapter").select_option("")
                verify_mission_goal(mobile,inventory_at_start)
                expect(mobile.locator('#metrics-totals [data-category=mcq] strong')).to_have_text(mobile.evaluate("(n)=>n.toLocaleString('en-IN')",sum(r["scoreable"] for c in inventory_at_start["chapters"] for r in c["records"] if r["category"] in ("mcq","imported","embedded"))))
                reading_slots=sum(totals[k] for k in ("mcq","imported","embedded"))-sum(r["scoreable"] for c in inventory_at_start["chapters"] for r in c["records"] if r["category"] in ("mcq","imported","embedded"))
                if reading_slots: expect(mobile.locator('#metrics-totals [data-category=mcq] .practice-reading-slots')).to_have_text(mobile.evaluate("(n)=>countPhrase(n,'reading-only question slot')",reading_slots))
                else: expect(mobile.locator('#metrics-totals [data-category=mcq] .practice-reading-slots')).to_have_count(0)
                icon.tap()
                expect(mobile.locator("#metrics-filter-panel")).to_be_hidden()
                icon.tap()
                mobile.locator("#metrics-chapter").select_option("Nursing-Foundations")
                mobile.reload()
                expect(mobile.locator("#metrics-filter-panel")).to_be_hidden()
                expect(mobile.locator(".history-period")).to_have_count(3)
                no_overflow(mobile)
                assert mobile.locator(".history-periods").evaluate("e=>{const r=[...e.children].map(c=>c.getBoundingClientRect());return r.length===3&&Math.max(...r.map(x=>x.top))-Math.min(...r.map(x=>x.top))<2&&Math.max(...r.map(x=>x.width))-Math.min(...r.map(x=>x.width))<2}")
                assert mobile.locator("#metrics .metrics-totals").evaluate("e=>[...e.children].every(c=>c.getBoundingClientRect().width>0)")
                verify_month_outcomes(mobile)
                print(f"V12.6 aligned Metrics cards passed at {width}x{height}.",flush=True)
                print(f"V12.4 compact Metrics filter and activity cards passed at {width}x{height}.",flush=True)
                mobile.goto(base+"?progress=1&chapter=Nursing-Foundations")
                expect(mobile.locator("#progress-list .completion-chapter").first).to_be_visible(timeout=30000)
                expect(mobile.locator("#progress-link")).to_have_attribute("aria-current","page")
                assert mobile.locator("#progress-link").evaluate("e=>getComputedStyle(e).backgroundColor")=="rgb(48, 78, 61)"
                assert mobile.locator("#progress-list .completion-chapter").first.evaluate("e=>getComputedStyle(e).backgroundColor")=="rgb(29, 51, 41)"
                if width<=600:
                    filter_icon=mobile.locator("#progress-filter-toggle")
                    expect(filter_icon).to_be_visible()
                    expect(filter_icon).to_have_attribute("aria-expanded","false")
                    expect(mobile.locator("#progress-filter-panel")).to_be_hidden()
                    expect(mobile.locator("#progress-filter-panel>summary")).to_be_hidden()
                    icon_box=filter_icon.bounding_box()
                    heading_box=mobile.locator(".progress-heading").bounding_box()
                    assert icon_box["width"]>=44 and icon_box["height"]>=44
                    inset=mobile.locator(".progress-heading").evaluate("e=>parseFloat(getComputedStyle(e).paddingRight)")
                    assert inset>=12 and abs(icon_box["x"]+icon_box["width"]+inset-heading_box["x"]-heading_box["width"])<=2
                    filter_icon.tap()
                    expect(mobile.locator("#progress-chapter")).to_be_visible()
                    expect(mobile.locator("#progress-chapter")).to_have_value("Nursing-Foundations")
                    filter_icon.tap()
                    expect(mobile.locator("#progress-filter-panel")).to_be_hidden()
                    expect(mobile.locator("#progress-list .completion-chapter").first).to_be_visible()
                    if width<=700:
                        assert mobile.locator("#progress-list .completion-chapter>summary>div>strong").first.evaluate("e=>parseFloat(getComputedStyle(e).fontSize)>=15")
                    filter_icon.tap()
                    mobile.locator("#progress-search").focus()
                    mobile.keyboard.press("Escape")
                    expect(mobile.locator("#progress-filter-panel")).to_be_hidden()
                    expect(filter_icon).to_be_focused()
                    filter_icon.tap()
                    expect(mobile.locator("#progress-chapter")).to_have_value("Nursing-Foundations")
                    no_overflow(mobile)
                    assert mobile.locator("#progress-filter-toggle").evaluate("e=>e.getBoundingClientRect().width>=44&&e.getBoundingClientRect().height>=44")
                    print(f"V12.1 compact progress filter icon passed at {width}x{height}.",flush=True)
                else:
                    expect(mobile.locator("#progress-filter-toggle")).to_be_visible()
                    expect(mobile.locator("#progress-filter-panel")).to_be_hidden()
                    mobile.locator("#progress-filter-toggle").tap()
                    expect(mobile.locator("#progress-chapter")).to_be_visible()
                for panel_id,inside in (("#progress-summary-panel","#progress-summary"),("#progress-filter-panel","#progress-chapter")):
                    panel=mobile.locator(panel_id)
                    summary=mobile.locator("#progress-filter-toggle") if panel_id=="#progress-filter-panel" else panel.locator(":scope > summary")
                    assert summary.bounding_box()["height"]>=44
                    summary.tap()
                    expect(mobile.locator(inside)).to_be_hidden()
                    expect(mobile.locator("#progress-list .completion-chapter").first).to_be_visible()
                    summary.tap()
                    expect(mobile.locator(inside)).to_be_visible()
                    no_overflow(mobile)
                print(f"V12 independent progress panels passed at {width}x{height}.",flush=True)
                expect(mobile.locator(".completion-chapter").first).not_to_have_attribute("open","")
                expand_chapter(mobile,"progress")
                verify_video_folders(mobile)
                expand_chapter(mobile,"progress")
                expect(mobile.locator(".completion-category[open]")).to_have_count(0)
                for section in ["theory","mcq","mock","pyq"]:
                    expect(mobile.locator(f".completion-category[data-kind={section}]")).to_have_count(1)
                expect(mobile.locator(".completion-resource")).to_have_count(0)
                mobile.locator(".completion-category[data-kind=theory]>summary").tap()
                expect(mobile.locator(".completion-category[data-kind=theory] .completion-resource").first).to_be_visible()
                expect(mobile.locator(".completion-category[data-kind=theory] .completion-resource [data-role=status]").first).to_have_text("Not started")
                expect(mobile.locator(".completion-category:not([data-kind=theory]) .completion-resource")).to_have_count(0)
                for section in ["theory","mcq","mock","pyq"]:
                    group=mobile.locator(f".completion-category[data-kind={section}]")
                    assert group.locator(":scope > summary").bounding_box()["height"]>=44
                    if group.get_attribute("open") is None:
                        group.locator(":scope > summary").tap()
                    expect(group.locator(".completion-resource").first).to_be_visible()
                    assert group.locator(".completion-resource").first.evaluate("e=>{const a=e.querySelector('.completion-resource-link').getBoundingClientRect(),c=e.querySelector('.completion-control').getBoundingClientRect();return c.left>=a.right-1&&Math.abs(c.top-a.top)<=1}")
                    assert group.locator(".completion-resource input").evaluate_all("(els,k)=>els.every(e=>studyFolderKind(progressCatalog.find(r=>r.path===e.dataset.progressPath)?.kind)===k)",section)
                    if width==360:
                        checkbox=group.locator(".completion-resource input").first
                        expect(group.locator(".completion-resource [data-role=status]").first).to_have_text("Not started")
                        checkbox.check()
                        expect(group.locator(".completion-resource [data-role=status]").first).to_have_text("Completed")
                        expect(group.locator(".completion-resource input").first).to_be_checked()
                        assert mobile.evaluate("p=>Object.hasOwn(loadCompletion(),p)",group.locator(".completion-resource input").first.get_attribute("data-progress-path"))
                        group.locator(".completion-resource input").first.uncheck()
                        expect(group.locator(".completion-resource input").first).not_to_be_checked()
                        expect(group.locator(".completion-resource [data-role=status]").first).to_have_text("Not started")
                        assert group.locator(".completion-resources").evaluate("e=>getComputedStyle(e).animationName")== "none"
                    group.locator(":scope > summary").tap()
                    expect(group.locator(".completion-resource").first).not_to_be_visible()
                    no_overflow(mobile)
                mobile.locator("#progress-kind").select_option("mcq")
                expect(mobile.locator(".completion-chapter").first).not_to_have_attribute("open","")
                expand_folders(mobile,"progress","mcq")
                expect(mobile.locator(".completion-category[data-kind=mcq] .completion-resource").first).to_be_visible()
                expect(mobile.locator(".completion-category[data-kind=theory]")).to_have_count(0)
                no_overflow(mobile)
                print("V11.6 mobile disclosures and isolated progress categories passed.",flush=True)
                assert mobile.locator("#progress-chapter").bounding_box()["height"]>=43
                no_overflow(mobile)
            if width in (320,390):
                mobile.goto(base+"?"+urlencode({"doc":"Chapters/Nursing-Foundations/Previous-Year-Questions/"}))
                ready(mobile)
                expect(mobile.locator("#unified-pyq")).to_be_visible()
                mobile.locator("#unified-pyq").get_by_role("button",name="Show question filters").tap()
                mobile.locator("#unified-pyq").get_by_role("searchbox",name="Search previous year questions").fill("Cheyne")
                expect(mobile.locator('.unified-pyq-card[data-source-path$="03C-Respiration-Reported-Evidence.md"]')).to_have_count(0)
                mobile.locator("#unified-pyq .unified-pyq-resources > summary").click()
                expect(mobile.locator('#unified-pyq .unified-pyq-resources a[href*="/03c-respiration-reported-evidence-"]')).to_be_visible()
                no_overflow(mobile)
            if width == 320:
                mobile.goto(base+"?"+urlencode({"doc":"Chapters/Nursing-Foundations/Previous-Year-Questions/01-Nursing-Process-Reported-Evidence.md"}))
                ready(mobile)
                expect(mobile.locator(".pyq-card").first).to_be_visible()
                no_overflow(mobile)
                mobile.goto(base + "?" + urlencode({"doc": flow}))
                ready(mobile)
                small_chart=mobile.locator(".flowchart-card").first
                small_chart.scroll_into_view_if_needed()
                expect(small_chart).to_have_attribute("data-diagram-state", "ready", timeout=90000)
                no_overflow(mobile)
                expect(mobile.locator(".reading-location")).to_be_hidden()
                assert mobile.locator(".topbar").evaluate("e=>getComputedStyle(e).position")== "sticky"
                mobile.locator("#reader-panel-toggle-0").tap()
                expect(mobile.locator(".reading-location")).to_be_visible()
                assert mobile.locator(".reading-location").evaluate("e=>getComputedStyle(e).position==='static'")
                mobile.locator("#reader-panel-toggle-0").tap()

            mobile.goto(base+"?"+urlencode({"doc":"Chapters/Nursing-Foundations/README.md"}))
            ready(mobile)
            verify_chapter_folders(mobile)
            print(f"V11.8 chapter index isolated closed folders and 44px targets at {width}x{height}.",flush=True)
            print(f'Touch layout {width}x{height}: search, theme persistence, reader controls, quiz targets and timer passed.', flush=True)
            ctx.close()
        # Meaningful completion motion in a clean browser, independent of prior learner history.
        motion_ctx=browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,reduced_motion="no-preference")
        motion_page=motion_ctx.new_page()
        motion_page.goto(base+"?"+urlencode({"doc":sample}))
        ready(motion_page)
        assert motion_page.evaluate("""()=>{const card=NursingStreak.renderStudyStreak();document.body.append(card);const action=card.querySelector('.streak-check-in');action.click();const first=card.querySelectorAll('.study-confetti').length;action.click();const repeat=card.querySelectorAll('.study-confetti').length;const saved=NursingStreak.readRecordedDays().length;card.remove();return first===1&&repeat===0&&saved===0&&action.getAttribute('aria-pressed')==='false'}""")
        assert motion_page.evaluate("""async p=>{
          const bank=parseBank(await read(p)).items,day=localDay();localStorage.setItem('nursing-daily-challenge-v1',JSON.stringify({day,path:p}));
          const a=Object.fromEntries(bank.slice(0,4).map(q=>[q.id,q.key]));const before=recordRoutine(p,bank,a);
          const fifth=bank[4],done=recordRoutine(p,bank,{[fifth.id]:fifth.key}),repeat=recordRoutine(p,bank,{[fifth.id]:fifth.key});
          return !before.completion&&done.completion?.message==='Daily nursing challenge complete!'&&!repeat.completion&&document.querySelectorAll('.study-completion-notice .study-confetti').length===1;
        }""",sample)
        expect(motion_page.locator(".study-completion-notice")).to_contain_text("Daily nursing challenge complete!")
        assert motion_page.evaluate("""async()=>{
          const p='Chapters/Community-Health-Nursing/Mock-Tests/Community-Health-Nursing-Mock-Test-04-120-Original-MCQs.md',bank=parseBank(await read(p)).items,a=Object.fromEntries(bank.slice(0,44).map(q=>[q.id,q.key])),before=recordRoutine(p,bank,a);
          const q=bank[44],done=recordRoutine(p,bank,{[q.id]:q.key}),again=recordRoutine(p,bank,{[q.id]:q.key});return before.after===49&&!before.completion&&done.after===50&&done.completion?.keys[0].startsWith('daily-goal:')&&!again.completion&&document.querySelectorAll('.study-completion-notice .study-confetti').length===1
        }""")
        expect(motion_page.locator(".study-completion-notice")).to_contain_text("50-MCQ daily goal complete!")
        no_overflow(motion_page)
        motion_page.reload()
        ready(motion_page)
        expect(motion_page.locator(".study-completion-notice,.study-confetti")).to_have_count(0)
        assert motion_page.evaluate("dailyStudyStats(loadRoutine(),currentStudyMarks(),localDay()).total")==50
        motion_ctx.close()
        print("Saved check-in, distinct challenge/goal crossing, no repeated answer or refresh motion passed.",flush=True)
        # Native editorial excerpts and catalog use exact active source records.
        native_inventory=json.loads((site/"study-metrics.json").read_text(encoding="utf-8"))
        native_samples=json.loads((site.parent/"deployment/chapter-landing-examples.json").read_text(encoding="utf-8"))["examples"]
        native_route_by_source={source:route for route,source in json.loads((site/"native-nursing-study-routes.json").read_text(encoding="utf-8"))["routes"].items()}
        assert set(native_samples)=={c["id"] for c in native_inventory["chapters"] if c["id"]!="General-Knowledge-and-Aptitude"}
        for width,height in [(1440,900),(390,844)]:
            native_ctx=browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce")
            native_page=native_ctx.new_page()
            for chapter,item in native_samples.items():
                native_page.goto(base+"nursing/"+chapter.lower()+"/",wait_until="domcontentloaded")
                expect(native_page.locator("body.reader-ready #reader")).to_be_visible(timeout=30000)
                expect(native_page.locator("#reader")).to_have_attribute("data-surface","overview")
                expect(native_page.locator(".study-example")).to_have_count(0)
                guide=native_page.locator("#chapter-source-guide")
                guide.locator("summary").click()
                expect(guide.get_by_role("link",name="Practise the original question bank",exact=True)).to_have_attribute("href","./"+native_route_by_source[item["path"]].lstrip("/"))
                expect(guide.get_by_role("link",name=item["source"],exact=True)).to_have_attribute("href",item["url"])
                no_overflow(native_page)
            native_page.goto(base+"nursing/general-knowledge-and-aptitude/",wait_until="domcontentloaded")
            expect(native_page.locator("body.reader-ready #reader")).to_be_visible(timeout=30000)
            expect(native_page.locator("#chapter-guide-intro")).to_be_visible()
            expect(native_page.locator(".study-example")).to_have_count(0)
            no_overflow(native_page)
            native_page.goto(base+"norcet/mock-tests/",wait_until="domcontentloaded")
            expect(native_page.locator("main h1")).to_have_text("Free NORCET 12 Mains Mock Tests")
            expect(native_page.locator(".series-overview")).to_contain_text("Tentative AIIMS dates")
            expect(native_page.locator(".series-overview").get_by_role("link",name="Official calendar",exact=False)).to_have_attribute("href","https://www.aiimsexams.ac.in/landingpage/key-dates")
            expect(native_page.locator(".series-overview")).to_contain_text("10 Apr 2027")
            expect(native_page.locator(".series-overview")).to_contain_text("30 Apr 2027")
            published_chapter_mocks={r["path"] for c in native_inventory["chapters"] for r in c["records"] if r["category"]=="mock" and r["path"].startswith("Chapters/") and "/Mock-Tests/" in r["path"] and r["slots"]>0 and (m:=native_inventory["resources"].get(r["path"],{})).get("type")=="Mock test" and not m.get("draft") and not m.get("historical")}
            published_practice_keys={key for c in native_inventory["chapters"] for r in c["records"] if r["category"] in ("mcq","imported","embedded") and r["scoreable"]>0 and (m:=native_inventory["resources"].get(r["path"],{})) and not m.get("draft") and not m.get("historical") and m.get("type")!="Draft question set" for key in r["questionKeys"]}
            chapter_cta=native_page.get_by_role("link",name="Chapter-wise Mock Tests",exact=False)
            practice_cta=native_page.get_by_role("link",name="Practice Questions by Chapter",exact=False)
            expect(chapter_cta).to_contain_text(native_page.evaluate("(n)=>n.toLocaleString('en-IN')",len(published_chapter_mocks))+" chapter mock tests")
            expect(chapter_cta).to_have_attribute("href","./nursing-progress/mocks/")
            expect(practice_cta).to_contain_text(native_page.evaluate("(n)=>n.toLocaleString('en-IN')",len(published_practice_keys))+" unique answerable questions")
            expect(practice_cta).to_have_attribute("href","./nursing-progress/practice/")
            assert native_page.evaluate("document.documentElement.scrollWidth<=innerWidth+2")

            expect(native_page.locator("#catalog .card[data-paper]:not([data-archived])")).to_have_count(native_inventory["masterSeries"]["banks"],timeout=30000)
            expect(native_page.locator(".series-overview")).to_contain_text("NORCET 12 · 2027 free mocks")
            expect(native_page.get_by_role("heading",name="Free NORCET 12 Mains Mock Tests",exact=True)).to_be_visible()
            expect(native_page.locator("#catalog .card[data-paper]:not([data-archived]) .card-meta").filter(has_text="NORCET 12 2027 preparation")).to_have_count(0)
            expect(native_page.locator('[data-upcoming-family="nursing"]')).to_contain_text("More NORCET Mains mock tests in preparation")
            assert native_page.evaluate("""()=>{const featured=document.querySelector(".weekly-feature"),upcoming=document.querySelector("[data-scheduled-upcoming]"),past=[...document.querySelectorAll(".catalog-heading")].find(e=>e.textContent.includes("Past mocks"));return Boolean(featured&&upcoming&&past&&(featured.compareDocumentPosition(upcoming)&Node.DOCUMENT_POSITION_FOLLOWING)&&(upcoming.compareDocumentPosition(past)&Node.DOCUMENT_POSITION_FOLLOWING))}"""),"Current mock, upcoming, then past mocks expected"
            expect(native_page.locator("#norcet-native-guide")).to_be_visible()
            expect(native_page.locator('#norcet-native-guide a[href="./nursing/"]')).to_have_count(1)
            expect(native_page.locator('#norcet-native-guide a[href*="study-directory"]')).to_have_count(0)
            expect(native_page.locator("#catalog .public-study-card")).to_have_count(0)
            expect(native_page.locator('link[rel="canonical"]')).to_have_attribute("href","https://www.justmockai.com/norcet/mock-tests/")
            no_overflow(native_page)
            # Old mock bookmarks follow the exact current version to its
            # native route; archived versions retain a clean, exact alias.
            masters=native_inventory["masterSeries"]
            active=next(r for r in masters["records"] if r["profile"]=="norcet-mains-practice" and r["number"]==4)
            # Observe the previous document through the pending response
            # without locator/evaluate calls that themselves await navigation.
            native_page.add_init_script("""(()=>{
          const url=new URL(location.href);
          if(!url.searchParams.has('paper'))return;
          const key='fixture-redirect-cover-master';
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
            sessionStorage.setItem(key,JSON.stringify({seen,lost,atHide,clean:!p.has('paper')&&p.get('paper-id')==='mains-004-v2',path:location.pathname}));
          },{once:true});
        })()""")
            held_mock=[]
            def hold_mock(route):
                if route.request.is_navigation_request():held_mock.append(route)
                else:route.continue_()
            mock_destination="**/norcet/mock-tests/mock-004/**"
            native_page.route(mock_destination,hold_mock)
            with native_page.expect_request(lambda r:urlsplit(r.url).path=="/norcet/mock-tests/mock-004/" and r.is_navigation_request(),timeout=30000):
                native_page.goto(base+"master-series.html?"+urlencode([("paper",active["path"]),("extra","first"),("extra","second")])+"#main",wait_until="domcontentloaded")
            native_page.wait_for_timeout(500)
            assert len(held_mock)==1
            held_mock.pop().continue_()
            native_page.unroute(mock_destination,hold_mock)
            native_page.wait_for_url("**/norcet/mock-tests/mock-004/**",timeout=30000)
            expect(native_page.locator('#catalog [data-paper="'+active["path"]+'"]')).to_be_visible()
            expect(native_page.locator("#workspace-startup")).to_have_count(0)
            cover=native_page.evaluate("JSON.parse(sessionStorage.getItem('fixture-redirect-cover-master'))")
            assert cover=={"seen":True,"lost":False,"atHide":True,"clean":True,"path":"/master-series.html"},cover
            assert ".md" not in native_page.url and "paper=" not in native_page.url
            assert urlsplit(native_page.url).fragment=="main" and "extra=first&extra=second" in native_page.url
            archived=next(r for r in masters["archives"] if r["archived"] and r["number"]==4)
            native_page.goto(base+"master-series.html?"+urlencode({"paper":archived["path"]}),wait_until="domcontentloaded")
            archived_card=native_page.locator('#catalog [data-paper="'+archived["path"]+'"][data-archived]')
            expect(archived_card).to_be_visible(timeout=30000)
            assert ".md" not in native_page.url and "paper-id=" in native_page.url
            assert native_page.evaluate("p=>SarkariPeExams.masterAliasSource(new URL(location.href).searchParams.get('paper-id'))===p",archived["path"])
            native_page.reload(wait_until="domcontentloaded")
            expect(archived_card).to_be_visible(timeout=30000)
            assert native_page.evaluate("Object.keys(localStorage).every(k=>!k.startsWith('nursing-master-series-v1:'))")
            native_page.goto(base+"master-series.html",wait_until="domcontentloaded")
            expect(native_page.locator(".rank-preview")).to_have_count(0)
            native_ctx.close()
            print(f"Native source-checked examples: {len(native_samples)} chapters and full mock catalog at {width}x{height}.",flush=True)
        # Browser history must keep the correct native mock list, even with a
        # pending paper fetch, a real synthetic attempt or completed result.
        nav_ctx=browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,reduced_motion="reduce")
        try:
            nav_page=nav_ctx.new_page()
            nav_page.goto(base+"?exam=nursing",wait_until="domcontentloaded")
            expect(nav_page.locator("#workspace-startup")).to_have_count(0,timeout=30000)
            expect(nav_page.locator("#home")).to_be_visible()
            expect(nav_page.locator("#master-series-nav")).to_be_visible()
            nav_page.locator("#master-series-nav").click()
            nav_page.wait_for_url("**/norcet/mock-tests/")
            nav_rec=next(r for r in native_inventory["masterSeries"]["records"] if r["profile"]=="norcet-mains-practice" and r["number"]==4)
            nav_card=nav_page.locator('#catalog [data-paper="'+nav_rec["path"]+'"]')
            expect(nav_card).to_be_visible(timeout=30000)
            nav_card.get_by_role("button",name="Open Mock Test").click()
            expect(nav_page.locator("dialog.exam-instructions[open]")).to_be_visible()
            nav_page.go_back(wait_until="domcontentloaded")
            expect(nav_page.locator("dialog.exam-instructions[open]")).to_have_count(0)
            expect(nav_card).to_be_visible()
            assert urlsplit(nav_page.url).path=="/norcet/mock-tests/"
            nav_page.go_forward(wait_until="domcontentloaded")
            expect(nav_card).to_be_visible()
            expect(nav_page.locator("dialog.exam-instructions[open],#exam:visible")).to_have_count(0)
            assert nav_page.evaluate("Object.keys(localStorage).every(k=>!k.startsWith('nursing-master-series-v1:'))")
            # A cancelled opening must not save a late attempt after its fetch resolves.
            nav_page.evaluate("""p=>{let release;const gate=new Promise(r=>release=r),original=fetch.bind(window);
              window.__navRelease=release;window.__navRequests=0;window.__navDone=0;
              window.fetch=(input,init)=>{const path=decodeURIComponent(new URL(typeof input==='string'?input:input.url||String(input),document.baseURI).pathname);
                if(!path.endsWith('/source-cache/'+p))return original(input,init);
                window.__navRequests++;return gate.then(()=>original(input,init)).finally(()=>window.__navDone++)};
            }""",nav_rec["path"])
            nav_card.get_by_role("button",name="Start Strict Simulation").click()
            acknowledge_exam_instructions(nav_page,expected_mode="Strict exam simulation")
            nav_page.wait_for_function("window.__navRequests===1",timeout=10000)
            expect(nav_page.locator("#workspace-startup")).to_be_visible()
            nav_page.go_back(wait_until="domcontentloaded")
            expect(nav_card).to_be_visible()
            expect(nav_page.locator("#workspace-startup")).to_have_count(0)
            nav_page.evaluate("window.__navRelease()")
            nav_page.wait_for_function("window.__navDone===1",timeout=10000)
            nav_page.wait_for_timeout(500)
            expect(nav_page.locator("#exam")).to_be_hidden()
            assert nav_page.evaluate("Object.keys(localStorage).every(k=>!k.startsWith('nursing-master-series-v1:'))")
            nav_card.get_by_role("button",name="Start Strict Simulation").click()
            acknowledge_exam_instructions(nav_page,expected_mode="Strict exam simulation")
            expect(nav_page.locator("#exam .question")).to_be_visible(timeout=30000)
            nav_page.locator("input[name=answer][value=A]").check()
            nav_page.get_by_role("button",name="Mark for Review").click()
            saved=nav_page.evaluate("p=>JSON.parse(localStorage.getItem('nursing-master-series-v1:active:'+p))",nav_rec["path"])
            nav_page.go_back(wait_until="domcontentloaded")
            expect(nav_card).to_be_visible()
            assert urlsplit(nav_page.url).path=="/norcet/mock-tests/"
            after=nav_page.evaluate("p=>JSON.parse(localStorage.getItem('nursing-master-series-v1:active:'+p))",nav_rec["path"])
            for field in ("id","signature","start","answers","marked"):
                assert after.get(field)==saved.get(field),(field,after.get(field),saved.get(field))
            nav_card.get_by_role("button",name="Resume timed attempt",exact=True).click()
            expect(nav_page.locator("input[name=answer][value=A]")).to_be_checked(timeout=30000)
            expect(nav_page.get_by_role("button",name="Remove Review Mark")).to_be_visible()
            # Back while the submit confirmation is open must close it without submitting.
            nav_page.get_by_role("button",name="Submit Test",exact=True).click()
            expect(nav_page.locator("dialog.exam-action-dialog[open]")).to_be_visible()
            nav_page.go_back(wait_until="domcontentloaded")
            expect(nav_card).to_be_visible()
            expect(nav_page.locator("dialog.exam-action-dialog[open]")).to_have_count(0)
            nav_card.get_by_role("button",name="Resume timed attempt",exact=True).click()
            expect(nav_page.locator("input[name=answer][value=A]")).to_be_checked(timeout=30000)
            submit_full_mock(nav_page)
            expect(nav_page.locator("#results")).to_be_visible()
            assert urlsplit(nav_page.url).path=="/norcet/mock-tests/mock-004/result/" and not urlsplit(nav_page.url).query
            saved_storage=nav_page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-master-series-v1:')).sort().map(k=>[k,localStorage.getItem(k)]))""")
            nav_page.go_back(wait_until="domcontentloaded")
            expect(nav_card).to_be_visible()
            assert urlsplit(nav_page.url).path=="/norcet/mock-tests/"
            nav_card.locator(".history summary").click()
            nav_card.locator(".history button").first.click()
            expect(nav_page.locator("#results")).to_be_visible()
            nav_page.get_by_role("button",name="Back to Mock Series").click()
            expect(nav_card).to_be_visible()
            assert nav_page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-master-series-v1:')).sort().map(k=>[k,localStorage.getItem(k)]))""")==saved_storage
            # On a direct result URL, the latest same-paper score from an
            # older source is still readable without invented answer review.
            history_key="nursing-master-series-v1:history:"+nav_rec["path"]
            old_fixture=nav_page.evaluate("""k=>{const before=localStorage.getItem(k),rows=JSON.parse(before),old={...rows[0],id:'synthetic-older-score',signature:'old-preserved-signature',finishedAt:Math.max(...rows.map(r=>r.finishedAt))+1,outcome:{score:0,total:160,correct:0,wrong:0,skipped:160},answers:{},marked:{}};localStorage.setItem(k,JSON.stringify([...rows,old]));return {before,after:localStorage.getItem(k)}}""",history_key)
            nav_page.add_init_script("""(()=>{if(!location.pathname.endsWith('/mock-004/result/'))return;const original=fetch.bind(window);window.fetch=(input,opts)=>{if(String(input).includes('/source-cache/')){window.__heldNursingResult=true;return new Promise(resolve=>{window.__releaseNursingResult=()=>resolve(original(input,opts))})}return original(input,opts)}})()""")
            nav_page.goto(base+"norcet/mock-tests/mock-004/result/",wait_until="domcontentloaded")
            nav_page.wait_for_function("window.__heldNursingResult===true")
            assert urlsplit(nav_page.url).path=="/norcet/mock-tests/mock-004/result/"
            assert nav_page.evaluate("history.state.justmockMasterView.attemptId")=="synthetic-older-score"
            # Refresh while the selected paper fetch is still unresolved.
            nav_page.reload(wait_until="domcontentloaded")
            nav_page.wait_for_function("window.__heldNursingResult===true")
            assert urlsplit(nav_page.url).path=="/norcet/mock-tests/mock-004/result/"
            assert nav_page.evaluate("history.state.justmockMasterView.attemptId")=="synthetic-older-score"
            assert nav_page.evaluate("k=>localStorage.getItem(k)",history_key)==old_fixture["after"]
            nav_page.evaluate("window.__releaseNursingResult()")
            expect(nav_page.locator("#results")).to_contain_text("Score: 0.00 / 160",timeout=30000)
            assert urlsplit(nav_page.url).path=="/norcet/mock-tests/mock-004/result/" and not urlsplit(nav_page.url).query
            nav_page.reload(wait_until="domcontentloaded")
            nav_page.wait_for_function("window.__heldNursingResult===true")
            nav_page.evaluate("window.__releaseNursingResult()")
            expect(nav_page.locator("#results")).to_contain_text("Score: 0.00 / 160",timeout=30000)
            assert nav_page.evaluate("k=>localStorage.getItem(k)",history_key)==old_fixture["after"]
            assert "synthetic-older-score" not in nav_page.url
            nav_page.evaluate("""()=>history.replaceState({...history.state,justmockMasterView:{...history.state.justmockMasterView,attemptId:'missing-exact-result'}},'',location.href)""")
            nav_page.reload(wait_until="domcontentloaded")
            expect(nav_page.get_by_role("heading",name="Saved result unavailable")).to_be_visible(timeout=30000)
            assert nav_page.evaluate("k=>localStorage.getItem(k)",history_key)==old_fixture["after"]
            nav_page.evaluate("([k,v])=>localStorage.setItem(k,v)",[history_key,old_fixture["before"]])
            nav_page.goto(base+"norcet/mock-tests/mock-007/result/",wait_until="domcontentloaded")
            expect(nav_page.get_by_role("heading",name="Saved result unavailable")).to_be_visible(timeout=30000)
            assert nav_page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-master-series-v1:')).sort().map(k=>[k,localStorage.getItem(k)]))""")==saved_storage
            nav_page.goto(base+"norcet/mock-tests/mock-004/",wait_until="domcontentloaded")
            expect(nav_card).to_be_visible(timeout=30000)
            nav_card.locator(".history summary").click()
            nav_card.locator(".history button").first.click()
            expect(nav_page.locator("#results")).to_be_visible()
            nav_page.get_by_role("button",name="Back to Mock Series").click()
            nav_page.wait_for_url("**/norcet/mock-tests/")
            expect(nav_card).to_be_visible(timeout=30000)
            assert nav_page.evaluate("""()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-master-series-v1:')).sort().map(k=>[k,localStorage.getItem(k)]))""")==saved_storage
            nav_card.get_by_role("button",name="Open Mock Test",exact=True).click()
            acknowledge_exam_instructions(nav_page,expected_mode="Flexible practice")
            expect(nav_page.locator("#exam .question")).to_be_visible(timeout=30000)
            nav_page.get_by_role("button",name="Pause Timer",exact=True).click()
            expect(nav_page.get_by_role("heading",name="Practice paused",exact=True)).to_be_visible()
            pause_key="nursing-master-series-v1:flex:active:"+nav_rec["path"]
            paused=nav_page.evaluate("k=>localStorage.getItem(k)",pause_key)
            nav_page.go_back(wait_until="domcontentloaded")
            expect(nav_card.get_by_role("button",name="Resume paused practice",exact=True)).to_be_visible()
            assert nav_page.evaluate("k=>localStorage.getItem(k)",pause_key)==paused
            nav_card.get_by_role("button",name="Resume paused practice",exact=True).click()
            expect(nav_page.get_by_role("heading",name="Practice paused",exact=True)).to_be_visible()
            nav_page.get_by_role("button",name="Save and Leave",exact=True).click()
            expect(nav_card.get_by_role("button",name="Resume paused practice",exact=True)).to_be_visible()
            assert urlsplit(nav_page.url).path=="/norcet/mock-tests/"
            # Direct legacy archive bookmark must return to the current native
            # list without altering the exact old paper's saved result.
            archive_rec=next(r for r in native_inventory["masterSeries"]["archives"] if r["archived"] and r["number"]==4)
            archive_key="nursing-master-series-v1:history:"+archive_rec["path"]
            nav_page.evaluate("""([k,r])=>{const now=Date.now();localStorage.setItem(k,JSON.stringify([{id:'synthetic-old-result',signature:r.signature,start:now-60000,lastSeen:now,finishedAt:now,answers:{},marked:{},outcome:{score:0,total:r.scoreable,correct:0,wrong:0,skipped:r.scoreable}}]))}""",[archive_key,archive_rec])
            archived_bytes=nav_page.evaluate("k=>localStorage.getItem(k)",archive_key)
            nav_page.goto(base+"master-series.html?"+urlencode({"paper":archive_rec["path"]}),wait_until="domcontentloaded")
            old_card=nav_page.locator('#catalog [data-paper="'+archive_rec["path"]+'"][data-archived]')
            expect(old_card).to_be_visible(timeout=30000)
            assert ".md" not in nav_page.url and "paper-id=" in nav_page.url
            old_card.locator(".history summary").click()
            old_card.locator(".history button").first.click()
            expect(nav_page.locator("#results")).to_contain_text("Score: 0.00 / 160",timeout=30000)
            nav_page.get_by_role("button",name="Back to Mock Series").click()
            nav_page.wait_for_url("**/norcet/mock-tests/")
            expect(nav_card).to_be_visible(timeout=30000)
            assert nav_page.evaluate("k=>localStorage.getItem(k)",archive_key)==archived_bytes
        finally:
            nav_ctx.close()
        print("Native NORCET mock list history, cancelled loading, saved attempt and result return verified.",flush=True)
        # Audit each chapter landing page from the checked-out candidate, not moving main.
        inventory=json.loads((site/"study-metrics.json").read_text(encoding="utf-8"))
        for width,height in [(1440,900),(390,844)]:
            audit=browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce")
            audit.route("https://raw.githubusercontent.com/**/*.md", lambda route: route.abort())
            audit_page=audit.new_page()
            for chapter_record in inventory["chapters"]:
                chapter_path="Chapters/"+chapter_record["id"]+"/README.md"
                audit_page.goto(base+"?"+urlencode({"doc":chapter_path}),wait_until="domcontentloaded")
                ready(audit_page)
                expect(audit_page.locator("#reader-title")).not_to_have_text("")
                assert audit_page.evaluate("()=>document.title.startsWith(document.querySelector('#reader-title').textContent)"), chapter_path
                expect(audit_page.locator(".index-resource-group[open]")).to_have_count(0)
                expect(audit_page.locator(".outline-card")).not_to_have_attribute("open","")
                topic_panel=audit_page.locator(".chapter-topic-disclosure")
                if topic_panel.count():
                    expect(topic_panel).to_have_attribute("open","")
                    for link in audit_page.locator(".chapter-destination-list a").all():
                        assert link.bounding_box()["height"]>=44, chapter_path
                for summary in audit_page.locator(".index-resource-group > summary").all():
                    assert summary.bounding_box()["height"]>=44, chapter_path
                if topic_panel.count():
                    topic_panel.locator(":scope > summary").click()
                no_overflow(audit_page)
                print(f"V11.9 chapter heading and disclosure audit {width}x{height}: {chapter_record['id']}",flush=True)
            assert audit_page.evaluate("""()=>{const host=document.createElement('div');addStudyCelebration(host,true);return host.querySelector('.study-celebration')?.getAttribute('aria-hidden')==='true'&&!host.querySelector('.study-confetti')}""")
            # Check the original illustrated bank with a real cold image in both viewports.
            image_path="Chapters/Perioperative-Nursing/MCQs/Image-Based-Surgical-Instrument-Recognition-10-MCQs.md"
            if any(r["path"]==image_path for c in inventory["chapters"] for r in c["records"]):
                img_pattern="**/media-cache/Chapters/Perioperative-Nursing/Assets/ibq-pilot-001.svg"
                held_image_requests=[]
                hold_image=lambda route: held_image_requests.append(route)
                audit_page.route(img_pattern,hold_image)
                audit_page.goto(base+"?"+urlencode({"doc":image_path}),wait_until="domcontentloaded")
                ready(audit_page)
                audit_page.get_by_role("button",name="Learn with instant feedback").click()
                pilot_img=audit_page.locator('.quiz-panel img[src$="ibq-pilot-001.svg"]')
                expect(pilot_img).to_be_visible()
                expect(pilot_img).to_have_attribute("width","640")
                expect(pilot_img).to_have_attribute("height","300")
                expect(pilot_img).to_have_attribute("alt",__import__("re").compile(r".*working end.*",__import__("re").I))
                assert pilot_img.evaluate("i=>i.naturalWidth===0"), "Cold image unexpectedly decoded before reservation check"
                cold=pilot_img.bounding_box()
                assert cold["height"]>80 and abs(cold["width"]/cold["height"]-640/300)<.08
                no_overflow(audit_page)
                # Release pending requests before unroute (unroute may already continue them).
                # A raw view request can be cancelled while switching to learning.
                for request in held_image_requests:
                    try:
                        request.continue_()
                    except Exception as exc:
                        if "Route is already handled" not in str(exc):
                            raise
                audit_page.unroute(img_pattern,hold_image)
                audit_page.wait_for_function("""()=>Array.from(document.querySelectorAll('.quiz-panel img')).some(i=>i.src.endsWith('ibq-pilot-001.svg')&&i.complete&&i.naturalWidth===640)""",timeout=30000)
                decoded=pilot_img.bounding_box()
                assert abs(decoded["height"]-cold["height"])<=2 and abs(decoded["width"]-cold["width"])<=2, "Cold image shifted during decode"
                audit_page.locator("input[name=learn-choice][value=B]").check()
                audit_page.get_by_role("button",name="Check answer").click()
                expect(audit_page.locator(".learn-feedback")).to_contain_text("Nice work")
                expect(pilot_img).to_be_visible()
                audit_page.once("dialog",lambda dialog:dialog.accept())
                audit_page.get_by_role("button",name="Exit learning").click()
                audit_page.get_by_role("button",name="Start timed practice").click()
                acknowledge_exam_instructions(audit_page)
                expect(pilot_img).to_be_visible()
                expect(audit_page.locator(".original-explanation")).to_have_count(0)
                audit_page.locator(".quiz-option input[value=B]").check()
                audit_page.get_by_role("button",name="Submit test").click()
                audit_page.get_by_role("button",name="Submit and see results").click()
                expect(audit_page.locator(".review-card").first.locator(".answer-comparison")).to_contain_text("Correct answer: B")
                review_img=audit_page.locator(".review-card").first.locator('img[src$="ibq-pilot-001.svg"]')
                expect(review_img).to_be_visible()
                expect(review_img).to_have_attribute("alt",__import__("re").compile(r".*working end.*",__import__("re").I))
                audit_page.wait_for_function("""()=>Array.from(document.querySelectorAll('.review-card img')).some(i=>i.src.endsWith('ibq-pilot-001.svg')&&i.complete&&i.naturalWidth===640)""",timeout=30000)
                no_overflow(audit_page)
                print(f"Image practice cold-load reservation, neutral alt, learning and timed review passed at {width}x{height}.",flush=True)
            # Exact publication holds: retained local history; no raw source or active quiz.
            held=inventory["publicationHolds"]
            assert held["slots"]==90 and held["scoreable"]==30 and 0<=held["uniqueStemsExcluded"]<=30
            assert len(held["paths"])==20 and len(held["draftPaths"])==16 and held["draftSlots"]==240
            assert any(r["path"].endswith("/Eye-and-ENT-Nursing-Mock-Test-01-120-MCQs.md") and r["slots"]==120 for c in inventory["chapters"] for r in c["records"])
            assert all(r["path"] not in held["paths"] for c in inventory["chapters"] for r in c["records"])
            audit_page.goto(base+"?"+urlencode({"doc":"Chapters/Respiratory-System/README.md"}),wait_until="domcontentloaded")
            ready(audit_page)
            expect(audit_page.locator("#content")).not_to_contain_text("60 imported MCQs")
            expect(audit_page.locator("#sections a[data-study-section=External-Practice-MCQs]")).to_have_count(0)
            held_test=next(p for p in held["paths"] if p.endswith("External-Test-03-30.md"))
            audit_page.evaluate("""p=>{localStorage.setItem('nursing-attempt-v1:'+p,JSON.stringify({signature:'retained-test',selected:{Q1:'A'},finished:false}));saveHistoryRow({path:p,id:'publication-hold-fixture',mode:'timed',score:1,percentage:10,total:30,correct:2,wrong:3,skipped:25,completedAt:1})}""",held_test)
            held_history=audit_page.evaluate("""p=>Object.fromEntries(Object.entries(localStorage).filter(([k])=>k.includes(p)||k.includes(encodeURIComponent(p))))""",held_test)
            assert held_history
            eye_plan="Chapters/Eye-and-ENT-Nursing/Mock-Tests/Eye-and-ENT-Nursing-Mock-Test-Plan.md"
            plan_source=audit_page.request.get(base+"source-cache/"+eye_plan)
            assert plan_source.ok and "Not yet published" in plan_source.text() and "Eye-and-ENT-Nursing-Mock-Test-01-120-MCQs.md" in plan_source.text()
            assert "Original-Only-Draft-Q" not in plan_source.text()
            for draft_path in held["draftPaths"]:
                assert audit_page.request.get(base+"source-cache/"+draft_path).status==404
                assert audit_page.request.get(base+"question-bank-cache/"+draft_path+".json").status==404
            for held_path in [p for p in held["paths"] if p not in held["draftPaths"]]+held["folderAliases"]+[p.rstrip("/") for p in held["folderAliases"]]+held["draftPaths"][:1]+held["draftPaths"][-1:]:
                audit_page.goto(base+"?"+urlencode({"doc":held_path}),wait_until="domcontentloaded")
                expect(audit_page.locator("#status")).to_have_text("Temporarily unavailable",timeout=30000)
                expect(audit_page.locator("[data-publication-hold=true]")).to_be_visible()
                expect(audit_page.locator("[data-publication-hold=true]")).to_contain_text("This resource is temporarily unavailable")
                expect(audit_page.locator("[data-publication-hold=true] > p").first).to_be_visible()
                expect(audit_page.get_by_role("link",name="Open chapter practice MCQs")).to_be_visible()
                expect(audit_page.locator("#reader .reader-layout")).to_be_hidden()
                expect(audit_page.locator("#practice")).to_have_count(0)
                if held_path==held_test:
                    expect(audit_page.locator("[data-publication-hold=true]")).to_contain_text("2 correct")
                    expect(audit_page.locator("[data-publication-hold=true]")).to_contain_text("unfinished attempt")
                if held_path in held["paths"]:
                    assert audit_page.request.get(base+"source-cache/"+held_path).status==404
                    assert audit_page.request.get(base+"question-bank-cache/"+held_path+".json").status==404
                no_overflow(audit_page)
            assert audit_page.evaluate("""p=>Object.fromEntries(Object.entries(localStorage).filter(([k])=>k.includes(p)||k.includes(encodeURIComponent(p))))""",held_test)==held_history
            print(f"Exact publication holds: 90 slots / 30 scoreable removed from active counts; local attempt and history retained at {width}x{height}.",flush=True)

            # Versioned Informatics bank: preserve old path, original attempts and saved questions.
            legacy_path="Chapters/Professional-Ethics-Law-and-Informatics/MCQs/08-Electronic-Medication-Administration-and-Barcode-Safety-16-MCQs.md"
            current_path="Chapters/Professional-Ethics-Law-and-Informatics/MCQs/08-Electronic-Medication-Administration-and-Barcode-Safety-16-MCQs-v2.md"
            previous=next(r for r in inventory["historicalRecords"] if r["path"]==legacy_path)
            active=next(r for c in inventory["chapters"] for r in c["records"] if r["path"]==current_path)
            assert previous["slots"]==active["slots"]==16
            assert not any(r["path"]==legacy_path for c in inventory["chapters"] for r in c["records"])
            audit_page.goto(base+"?"+urlencode({"doc":legacy_path}),wait_until="domcontentloaded")
            ready(audit_page)
            expect(audit_page.locator(".version-notice")).to_contain_text("Historical bank")
            expect(audit_page.get_by_role("button",name="Start timed practice",exact=True)).to_have_count(0)
            fixture=audit_page.evaluate("""async p=>{
              const items=parseBank(await read(p)).items,q=items[6],d=emptyRoutine(),day=localDay();
              updateRoutine(d,p,items,{[q.id]:'B'},day);
              d.banks[p].questions[practiceKey(q)].due=day;
              localStorage.setItem(routineKey,JSON.stringify(d));
              localStorage.setItem(completionKey,JSON.stringify({[p]:{slots:items.length,signature:bankSignature(items),at:new Date().toISOString()}}));
              localStorage.setItem('nursing-marks-v1',JSON.stringify([{path:p,stem:q.stem}]));
              const attempt={signature:bankSignature(items),selected:{[q.id]:'B'},at:6,deadline:Date.now()+600000,penalty:0,finished:false};
              localStorage.setItem('nursing-attempt-v1:'+p,JSON.stringify(attempt));
              return {signature:attempt.signature,stem:q.stem,history:localStorage.getItem(routineKey),completion:localStorage.getItem(completionKey),marks:localStorage.getItem('nursing-marks-v1')};
            }""",legacy_path)
            assert fixture["signature"]==previous["signature"]
            audit_page.reload(wait_until="domcontentloaded")
            ready(audit_page)
            expect(audit_page.get_by_role("button",name="Resume saved attempt",exact=True)).to_be_visible()
            expect(audit_page.get_by_role("button",name="Revise due questions",exact=True)).to_be_visible()
            expect(audit_page.locator(".version-notice")).to_contain_text("Historical progress: 1 / 16 checked")
            audit_page.get_by_role("button",name="Resume saved attempt",exact=True).click()
            expect(audit_page.locator(".question-stem")).to_contain_text(fixture["stem"])
            audit_page.goto(base+"?"+urlencode({"doc":current_path}),wait_until="domcontentloaded")
            ready(audit_page)
            expect(audit_page.locator(".version-notice")).to_contain_text("Current version")
            expect(audit_page.get_by_role("button",name="Start timed practice",exact=True)).to_be_visible()
            expect(audit_page.get_by_role("button",name="Resume saved attempt",exact=True)).to_have_count(0)
            assert audit_page.evaluate("""({p,q,f})=>{
              const saved=JSON.parse(localStorage.getItem('nursing-attempt-v1:'+p));
              return saved?.signature===f.signature&&saved.selected['7-6']==='B'
                &&localStorage.getItem('nursing-attempt-v1:'+q)===null
                &&localStorage.getItem(routineKey)===f.history
                &&localStorage.getItem(completionKey)===f.completion
                &&localStorage.getItem('nursing-marks-v1')===f.marks
                &&!progressCatalog.some(r=>r.path===p)&&progressCatalog.some(r=>r.path===q);
            }""",{"p":legacy_path,"q":current_path,"f":fixture})
            audit_page.goto(base+"?"+urlencode({"doc":legacy_path,"question":fixture["stem"],"session":"saved"}),wait_until="domcontentloaded")
            # Saved-question deep links enter learning immediately; the source notes are intentionally hidden.
            expect(audit_page.locator("#status")).to_have_text(__import__("re").compile(r"^Live source"),timeout=30000)
            expect(audit_page.locator("#practice[data-view=practice][data-learning=true]")).to_be_visible()
            expect(audit_page.locator("#content")).to_be_hidden()
            expect(audit_page.locator(".question-stem")).to_contain_text(fixture["stem"])
            assert audit_page.evaluate("(p)=>JSON.parse(localStorage.getItem('nursing-attempt-v1:'+p)).selected['7-6']==='B'",legacy_path)
            # The new native launch reads the same exact saved source identity.
            native_saved=audit_page.evaluate("""({p,stem})=>new URL(SarkariPeStudyRoutes.nativeHref(p,'&question='+encodeURIComponent(stem)+'&session=saved'),document.baseURI).href""",{"p":legacy_path,"stem":fixture["stem"]})
            assert "/nursing/" in native_saved and "/study/" in native_saved and "doc=" not in native_saved
            audit_page.goto(native_saved,wait_until="domcontentloaded")
            # Saved-question learning deliberately hides the source context, just as on the legacy URL.
            expect(audit_page.locator("#status")).to_have_text(__import__("re").compile(r"^Live source"),timeout=30000)
            expect(audit_page.locator("#practice[data-view=practice][data-learning=true]")).to_be_visible()
            expect(audit_page.locator("#content")).to_be_hidden()
            expect(audit_page.locator(".question-stem")).to_contain_text(fixture["stem"])
            assert audit_page.evaluate("({p,f})=>SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)===p&&localStorage.getItem(routineKey)===f.history&&localStorage.getItem(completionKey)===f.completion&&localStorage.getItem('nursing-marks-v1')===f.marks&&JSON.parse(localStorage.getItem('nursing-attempt-v1:'+p)).selected['7-6']==='B'",{"p":legacy_path,"f":fixture})
            expect(audit_page.locator('meta[name="robots"]')).to_have_attribute("content",re.compile("noindex"))
            no_overflow(audit_page)
            print(f"Informatics versioned bank history, saved attempt, bookmark, revision and inventory passed at {width}x{height}.",flush=True)
            # Psychology difficulty-only successor: exact 120 keys, isolated learner history.
            psychology_old="Chapters/Psychology-and-Sociology/Mock-Tests/Psychology-and-Sociology-Mock-01-120-Questions.md"
            psychology_new=psychology_old.replace(".md","-v2.md")
            psy_legacy=next(r for r in inventory["historicalRecords"] if r["path"]==psychology_old)
            psy_current=next(r for c in inventory["chapters"] for r in c["records"] if r["path"]==psychology_new)
            assert psy_legacy["signature"]=="98b074d9-120" and psy_current["signature"]=="1c93d984-120"
            assert psy_legacy["slots"]==psy_current["slots"]==120
            assert set(psy_legacy["questionKeys"])==set(psy_current["questionKeys"])
            assert not any(r["path"]==psychology_old for c in inventory["chapters"] for r in c["records"])
            psy_ctx=browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce")
            try:
                psy=psy_ctx.new_page()
                psy.goto(base+"?"+urlencode({"doc":psychology_old}),wait_until="domcontentloaded")
                ready(psy)
                expect(psy.locator(".version-notice")).to_contain_text("Historical bank")
                expect(psy.get_by_role("button",name="Start timed practice",exact=True)).to_have_count(0)
                expect(psy.get_by_role("button",name="Learn with instant feedback",exact=True)).to_have_count(0)
                seed=psy.evaluate("""async p=>{
                  const items=parseBank(await read(p)).items,q=items[2],now=Date.now();
                  const attempt={signature:bankSignature(items),selected:{[q.id]:q.key},at:2,deadline:now+600000,penalty:0,finished:false};
                  localStorage.setItem('nursing-attempt-v1:'+p,JSON.stringify(attempt));
                  return {attempt,stem:q.stem,id:q.id,key:q.key};
                }""",psychology_old)
                assert seed["attempt"]["signature"]==psy_legacy["signature"]
                psy.reload(wait_until="domcontentloaded")
                ready(psy)
                psy.get_by_role("button",name="Resume saved attempt",exact=True).click()
                expect(psy.locator(".question-stem")).to_contain_text(seed["stem"])
                psy.goto(base+"?"+urlencode({"doc":psychology_new}),wait_until="domcontentloaded")
                ready(psy)
                expect(psy.locator(".version-notice")).to_contain_text("Current version")
                expect(psy.get_by_role("button",name="Start timed practice",exact=True)).to_be_visible()
                expect(psy.get_by_role("button",name="Resume saved attempt",exact=True)).to_have_count(0)
                assert psy.evaluate("""({oldPath,newPath,seed})=>{
                  const a=JSON.parse(localStorage.getItem('nursing-attempt-v1:'+oldPath));
                  return a.signature===seed.attempt.signature&&a.deadline===seed.attempt.deadline&&a.selected[seed.id]===seed.key
                    &&localStorage.getItem('nursing-attempt-v1:'+newPath)===null;
                }""",{"oldPath":psychology_old,"newPath":psychology_new,"seed":seed})
                psy.evaluate("""({p,seed})=>{
                  localStorage.setItem('nursing-attempt-v1:'+p,JSON.stringify({...seed.attempt,finished:true}));
                }""",{"p":psychology_old,"seed":seed})
                psy.goto(base+"?"+urlencode({"doc":psychology_old}),wait_until="domcontentloaded")
                ready(psy)
                psy.get_by_role("button",name="Review saved result",exact=True).click()
                expect(psy.locator(".review-card").nth(2).locator(".question-stem")).to_contain_text(seed["stem"])
                expect(psy.locator(".review-card").nth(2).locator(".answer-comparison")).to_contain_text("Correct answer: "+seed["key"])
                expect(psy.get_by_role("button",name="Try again",exact=True)).to_have_count(0)
            finally:
                psy_ctx.close()
            print(f"Psychology exact difficulty successor, historic resume/result and separate new start passed at {width}x{height}.",flush=True)
            # Respiratory revision successors retain historical attempts on the exact former item.
            for resp_old,old_sig,new_sig,slots,overlap,replaced_at in (
                ("Chapters/Respiratory-System/MCQs/Day-01-Final-Mock-15.md","45a933a6-15","3484a190-15",15,12,1),
                ("Chapters/Respiratory-System/MCQs/Day-03-Final-Mock-30.md","754df042-30","5a2c3b5e-30",30,29,9),
            ):
                resp_new=resp_old.replace(".md","-v2.md")
                resp_legacy=next(r for r in inventory["historicalRecords"] if r["path"]==resp_old)
                resp_current=next(r for c in inventory["chapters"] for r in c["records"] if r["path"]==resp_new)
                assert resp_legacy["signature"]==old_sig and resp_current["signature"]==new_sig
                assert resp_legacy["slots"]==resp_current["slots"]==slots
                assert len(set(resp_legacy["questionKeys"])&set(resp_current["questionKeys"]))==overlap
                assert not any(r["path"]==resp_old for c in inventory["chapters"] for r in c["records"])
                resp_ctx=browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce")
                try:
                    resp=resp_ctx.new_page()
                    resp.goto(base+"?"+urlencode({"doc":resp_old}),wait_until="domcontentloaded")
                    ready(resp)
                    expect(resp.locator(".version-notice")).to_contain_text("Historical bank")
                    expect(resp.get_by_role("button",name="Start timed practice",exact=True)).to_have_count(0)
                    expect(resp.get_by_role("button",name="Learn with instant feedback",exact=True)).to_have_count(0)
                    seed=resp.evaluate("""async ({p,at})=>{
                      const items=parseBank(await read(p)).items,q=items[at],now=Date.now();
                      const attempt={signature:bankSignature(items),selected:{[q.id]:q.key},at,deadline:now+600000,penalty:0,finished:false};
                      localStorage.setItem('nursing-attempt-v1:'+p,JSON.stringify(attempt));
                      return {attempt,stem:q.stem,id:q.id,key:q.key};
                    }""",{"p":resp_old,"at":replaced_at})
                    assert seed["attempt"]["signature"]==old_sig
                    resp.reload(wait_until="domcontentloaded")
                    ready(resp)
                    resp.get_by_role("button",name="Resume saved attempt",exact=True).click()
                    expect(resp.locator(".question-stem")).to_contain_text(seed["stem"])
                    resp.goto(base+"?"+urlencode({"doc":resp_new}),wait_until="domcontentloaded")
                    ready(resp)
                    expect(resp.locator(".version-notice")).to_contain_text("Current version")
                    expect(resp.get_by_role("button",name="Start timed practice",exact=True)).to_be_visible()
                    expect(resp.get_by_role("button",name="Resume saved attempt",exact=True)).to_have_count(0)
                    assert resp.evaluate("""({oldPath,newPath,seed})=>{
                      const a=JSON.parse(localStorage.getItem('nursing-attempt-v1:'+oldPath));
                      return a.signature===seed.attempt.signature&&a.deadline===seed.attempt.deadline&&a.selected[seed.id]===seed.key
                        &&localStorage.getItem('nursing-attempt-v1:'+newPath)===null;
                    }""",{"oldPath":resp_old,"newPath":resp_new,"seed":seed})
                    resp.evaluate("""({p,seed})=>{
                      localStorage.setItem('nursing-attempt-v1:'+p,JSON.stringify({...seed.attempt,finished:true}));
                    }""",{"p":resp_old,"seed":seed})
                    resp.goto(base+"?"+urlencode({"doc":resp_old}),wait_until="domcontentloaded")
                    ready(resp)
                    resp.get_by_role("button",name="Review saved result",exact=True).click()
                    # Review shows eight questions per page. Navigate to the actual historical item.
                    expect(resp.locator(".review-range")).to_contain_text(f"Showing 1–8 of {slots} questions")
                    for page_index in range(replaced_at // 8):
                        resp.get_by_role("button",name="Next review page →",exact=True).click()
                        low=(page_index+1)*8+1
                        high=min((page_index+2)*8,slots)
                        expect(resp.locator(".review-range")).to_contain_text(f"Showing {low}–{high} of {slots} questions")
                    old_card=resp.locator(".review-card").filter(has=resp.get_by_role("heading",name=f"Question {replaced_at+1} of {slots}",exact=True))
                    expect(old_card).to_have_count(1)
                    expect(old_card.locator(".question-stem")).to_contain_text(seed["stem"])
                    expect(old_card.locator(".answer-comparison")).to_contain_text("Correct answer: "+seed["key"])
                    expect(resp.get_by_role("button",name="Try again",exact=True)).to_have_count(0)
                finally:
                    resp_ctx.close()
            print(f"Respiratory revision historical attempts and separate successors passed at {width}x{height}.",flush=True)
            # Study insights: independently exercise new UI with synthetic, browser-local data.
            audit_page.goto(base+"?"+urlencode({"doc":sample}),wait_until="domcontentloaded")
            ready(audit_page)
            fixture2=audit_page.evaluate("""async p=>{
              const items=parseBank(await read(p)).items,d=emptyRoutine(),day=localDay();
              const answers=Object.fromEntries(items.slice(0,5).map(q=>[q.id,[...'ABCD'].find(a=>a!==q.key)]));
              updateRoutine(d,p,items,answers,day);
              localStorage.setItem(routineKey,JSON.stringify(d));
              const attempt={signature:bankSignature(items),selected:{[items[0].id]:items[0].key},at:0,deadline:Date.now()+600000,penalty:0,finished:true};
              localStorage.setItem('nursing-attempt-v1:'+p,JSON.stringify(attempt));
              return {counts:difficultyCounts(items),attempt:JSON.stringify(attempt)};
            }""",sample)
            audit_page.reload(wait_until="domcontentloaded")
            ready(audit_page)
            difficulty=audit_page.get_by_role("combobox",name="Learning difficulty")
            expect(difficulty.locator("option[value=all]")).to_have_text(f"All ({fixture2['counts']['all']})")
            expect(difficulty.locator("option[value=easy]")).to_have_text(f"Easy ({fixture2['counts']['easy']})")
            difficulty.select_option("easy")
            audit_page.get_by_role("button",name="Learn with instant feedback").click()
            expect(audit_page.locator(".question-meta h3")).to_have_text(f"Question 1 / {fixture2['counts']['easy']}")
            expect(audit_page.locator(".question-meta .difficulty-label[data-level=easy]")).to_be_visible()
            audit_page.get_by_role("button",name="Exit learning").click()
            assert audit_page.evaluate("(p)=>readHistoryRows().filter(r=>r.path===p&&r.completedAt===null&&r.score===1).length",sample)==1
            assert audit_page.evaluate("(p)=>localStorage.getItem('nursing-attempt-v1:'+p)",sample)==fixture2["attempt"]
            audit_page.goto(base+"?exam=nursing",wait_until="domcontentloaded")
            weak=audit_page.locator("#weak-topics-panel")
            score_history=audit_page.locator("#test-history-panel")
            for theme in ("light","dark"):
                audit_page.evaluate("t=>SarkariPeThemes.set(t==='dark'?'midnight':'sky')",theme)
                audit_page.reload(wait_until="domcontentloaded")
                expect(audit_page.locator("html")).to_have_attribute("data-theme",theme)
                for panel in (audit_page.locator("#weak-topics-panel"), audit_page.locator("#test-history-panel")):
                    expect(panel).not_to_have_attribute("open","")
                    expect(panel.locator(":scope > .study-panel-body")).to_be_hidden()
                    expect(panel.locator(":scope > summary .insight-count")).to_be_visible()
                    panel.locator(":scope > summary").click()
                    expect(panel).to_have_attribute("open","")
                    expect(panel.locator(".insight-card").first).to_be_visible()
                    assert panel.locator(".insight-card").first.bounding_box()["height"] <= 240
                    assert panel.locator(".insight-metric").evaluate_all("els=>new Set(els.map(e=>getComputedStyle(e).backgroundColor)).size >= 2")
                    assert panel.locator(":scope > summary").bounding_box()["height"]>=44
                    panel.locator(":scope > summary").click()
                    expect(panel.locator(":scope > .study-panel-body")).to_be_hidden()
                    panel.locator(":scope > summary").click()
                    expect(panel.locator(".insight-card").first).to_be_visible()
                no_overflow(audit_page)
                print(f"Compact study insights {theme} {width}x{height}: collapsed defaults, count, color, size and reversible disclosure passed.",flush=True)
            expect(weak).to_contain_text("0 / 5 correct")
            expect(score_history).to_contain_text("Date not recorded")
            expect(score_history).to_contain_text("Duration unavailable")
            expect(score_history).to_contain_text("Score 1.00 / 44")
            result_filter=score_history.locator("#test-history-filter")
            assert result_filter.bounding_box()["width"]<200
            assert result_filter.bounding_box()["height"] >= (44 if width<=600 else 34)
            score_history.locator(":scope > .study-panel-body > .insight-filter select").select_option("Mock test")
            expect(score_history).to_contain_text("No saved session scores yet")
            score_history.locator(":scope > .study-panel-body > .insight-filter select").select_option("MCQ practice")
            expect(score_history).to_contain_text("Score 1.00 / 44")
            no_overflow(audit_page)
            weak.get_by_role("link",name="Practise this topic").click()
            expect(audit_page.locator("#practice[data-view=practice][data-learning=true]")).to_be_visible(timeout=30000)
            expect(audit_page.locator(".question-meta h3")).to_have_text("Question 1 / 5")
            no_overflow(audit_page)
            print(f"Weak topic direct practice, difficulty counts/filter, archived legacy score and category history passed at {width}x{height}.",flush=True)
            audit.close()

        # A fresh context contains only synthetic history, never the user's browser data.
        paged=browser.new_context(viewport={"width":390,"height":844},is_mobile=True,has_touch=True,reduced_motion="reduce")
        history_test=paged.new_page()
        history_test.add_init_script("""(() => {
          const p='Chapters/Nursing-Foundations/Mock-Tests/Synthetic-History.md';
          if(localStorage.getItem('history-test-seeded'))return;
          localStorage.setItem('history-test-seeded','1');
          for(let i=0;i<200;i++){
            const id='session-'+String(i).padStart(3,'0'),fp='fingerprint-'+String(i).padStart(3,'0'),attemptId='attempt-'+String(i).padStart(3,'0');
            localStorage.setItem('nursing-test-history-v1:'+encodeURIComponent(p)+':'+id, JSON.stringify({path:p,id,mode:'timed',kind:'Mock test',completedAt:i,score:1,percentage:100,total:1,correct:1,wrong:0,skipped:0,...(i?{elapsedMs:i===1?0:i*1000}:{})}));
            localStorage.setItem('nursing-question-timing-v1:'+encodeURIComponent(p)+':'+encodeURIComponent(fp)+':'+encodeURIComponent(attemptId),JSON.stringify({path:p,fingerprint:fp,attemptId,mode:'timed',completedAt:i,durationMs:i===0?null:i===1?0:i*1000,outcome:['skipped','correct','incorrect'][i%3],questionNumber:i+1}));
          }
          localStorage.setItem('nursing-recent-v1',JSON.stringify(Array.from({length:23},(_,i)=>({path:'Chapters/Nursing-Foundations/MCQs/Synthetic-'+i+'.md',tag:'original-'+i}))));
          localStorage.setItem('nursing-video-recent-v1',JSON.stringify(Array.from({length:20},(_,i)=>({id:i===0?'q4pI8nzTclw':'testvid'+String(i).padStart(4,'0'),title:'Synthetic video '+i,kind:'theory',chapter:'Nursing-Foundations'}))));
          localStorage.setItem('nursing-video-done-v1',JSON.stringify(['testvid0019']));
        })()""")
        history_test.goto(base+"?exam=nursing",wait_until="domcontentloaded")
        assert history_test.evaluate("()=>[readHistoryRows().length,readQuestionTimings().length]")==[200,200]
        history_bytes=history_test.evaluate("""()=>Object.fromEntries(Object.entries(localStorage).filter(([k])=>/^(nursing-(test-history|question-timing)-v1:|nursing-(recent|video-recent|video-done)-v1$)/.test(k)))""")
        panel=history_test.locator("#test-history-panel")
        expect(panel).to_be_visible(timeout=30000)
        panel.locator(":scope > summary").click()
        session_rows=panel.locator(":scope > .study-panel-body > .insight-card")
        session_pager=panel.locator(":scope > .study-panel-body > .history-pagination")
        expect(session_rows).to_have_count(10)
        expect(session_pager.locator(".history-page-range")).to_have_text("Page 1 / 20 · 1–10 of 200")
        session_pager.locator('[data-history-page="next"]').click()
        expect(session_rows).to_have_count(10)
        expect(session_pager.locator(".history-page-range")).to_have_text("Page 2 / 20 · 11–20 of 200")
        expect(session_pager.locator('[data-history-page="next"]')).to_be_focused()
        panel.locator(".timing-history > summary").click()
        timing=panel.locator(".timing-history")
        expect(timing.locator(".timing-history-row")).to_have_count(10)
        expect(timing.locator(".timing-history-row").first).to_contain_text("Question 200")
        timing.locator('[data-history-page="next"]').click()
        expect(timing.locator(".timing-history-row").first).to_contain_text("Question 190")
        expect(timing.locator(".history-page-range")).to_have_text("Page 2 / 20 · 11–20 of 200")
        assert timing.locator("#question-timing-filter").bounding_box()["height"]>=44
        assert timing.locator("#question-timing-filter").bounding_box()["width"]<200
        timing.locator("#question-timing-filter").select_option("correct")
        expect(timing.locator(".timing-history-row")).to_have_count(10)
        expect(timing.locator(".history-page-range")).to_have_text("Page 1 / 7 · 1–10 of 67")
        expect(timing.locator("#question-timing-filter")).to_be_focused()
        expect(history_test.locator("#recent .recent-entry")).to_have_count(10)
        expect(history_test.locator("#recent .history-page-range")).to_have_text("Page 1 / 3 · 1–10 of 23")
        if history_test.locator("#recent-panel").get_attribute("open") is None:
            history_test.locator("#recent-panel > summary").click()
        history_test.locator('#recent [data-history-page="next"]').click()
        expect(history_test.locator("#recent .history-page-range")).to_have_text("Page 2 / 3 · 11–20 of 23")
        if history_test.locator("#video-resume-panel").get_attribute("open") is None:
            history_test.locator("#video-resume-panel > summary").click()
        videos=history_test.locator("#home-video-resume")
        expect(videos.locator(".home-video-resume-row")).to_have_count(10)
        expect(videos.locator(".home-video-resume-row").first).to_contain_text("Nursing Wallah")
        expect(videos.locator(".history-page-range")).to_have_text("Page 1 / 2 · 1–10 of 19")
        videos.locator('[data-history-page="next"]').click()
        expect(videos.locator(".home-video-resume-row")).to_have_count(9)
        expect(videos.locator(".history-page-range")).to_have_text("Page 2 / 2 · 11–19 of 19")
        videos.locator(".history-video-filter").click()
        expect(videos.locator(".history-page-range")).to_have_text("Page 1 / 2 · 1–10 of 20")
        videos.locator('[data-history-page="next"]').click()
        expect(videos.locator(".home-video-resume-row")).to_have_count(10)
        expect(videos.locator(".home-video-resume-row").last.locator("button")).to_have_attribute("aria-pressed","true")
        assert history_test.evaluate("""()=>Object.fromEntries(Object.entries(localStorage).filter(([k])=>/^(nursing-(test-history|question-timing)-v1:|nursing-(recent|video-recent|video-done)-v1$)/.test(k)))""")==history_bytes
        assert history_test.evaluate("()=>[readHistoryRows().length,readQuestionTimings().length,JSON.parse(localStorage.getItem('nursing-recent-v1')).length,JSON.parse(localStorage.getItem('nursing-video-recent-v1')).length]")==[200,200,23,20]
        no_overflow(history_test)
        # Only this separate synthetic action may write recent history. Reopening a path
        # preserves its original metadata and adds no duplicates or fabricated old records.
        assert history_test.evaluate("""()=>{remember('Chapters/Nursing-Foundations/MCQs/Synthetic-22.md');const rows=JSON.parse(localStorage.getItem('nursing-recent-v1'));return rows.length===23&&rows[0].tag==='original-22'&&rows[22].tag==='original-21'}""")
        assert history_test.evaluate("""()=>{remember('Chapters/Nursing-Foundations/MCQs/New-Synthetic.md');const rows=JSON.parse(localStorage.getItem('nursing-recent-v1'));return rows.length===24&&rows[0].path.endsWith('/New-Synthetic.md')&&rows[1].tag==='original-22'&&rows[23].tag==='original-21'}""")
        # Direct master-series history is likewise paged without touching saved attempts.
        paper=history_test.evaluate("async()=>{const m=await (await fetch('./study-metrics.json')).json();return m.masterSeries.records[0].path}")
        history_test.evaluate("""p=>{const key='nursing-master-series-v1:history:'+p; localStorage.setItem(key,JSON.stringify(Array.from({length:200},(_,i)=>({id:'master-'+i,finishedAt:i+1,outcome:{score:1,total:160},...(i?{timing:{durationMs:i===1?0:i*1000}}:{})}))))}""",paper)
        history_test.goto(base+"master-series.html",wait_until="domcontentloaded")
        paper_card=history_test.locator(".card[data-paper]").filter(has=history_test.locator(".history"))
        expect(paper_card).to_have_count(1,timeout=30000)
        master_history_bytes=history_test.evaluate("p=>localStorage.getItem('nursing-master-series-v1:history:'+p)",paper)
        saved_history=paper_card.locator(".history")
        saved_history.locator(":scope > summary").click()
        expect(saved_history.locator(".master-history-body > button")).to_have_count(10)
        expect(saved_history.locator(".history-page-range")).to_have_text("Page 1 / 20 · 1–10 of 200")
        saved_history.locator('[data-history-page="next"]').click()
        expect(saved_history.locator(".master-history-body > button")).to_have_count(10)
        expect(saved_history.locator(".history-page-range")).to_have_text("Page 2 / 20 · 11–20 of 200")
        expect(saved_history.locator('[data-history-page="next"]')).to_be_focused()
        assert history_test.evaluate("p=>localStorage.getItem('nursing-master-series-v1:history:'+p)",paper)==master_history_bytes
        no_overflow(history_test)
        paged.close()
        print("200 synthetic question/session records, recent study and video history: 10/page, preserved records, focus and mobile layout passed.",flush=True)
        browser.close()
        print("Desktop/mobile integration, real diagram, hidden answers, score, bookmark reload, and timer expiry passed.", flush=True)
finally:
    server.shutdown()
    server.server_close()
