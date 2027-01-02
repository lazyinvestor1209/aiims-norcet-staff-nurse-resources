"""Exact generated routes, clean browser contexts and before/after CSS captures.
No remote learner data, writes, credentials or network dependencies."""
from datetime import datetime, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
import json, os, re, subprocess
from playwright.sync_api import sync_playwright, expect

SITE=Path(__file__).resolve().parent
OUT=Path(os.environ.get("CROSS_EXAM_SCREENSHOTS","/tmp/cross-exam-preview"))
OUT.mkdir(parents=True,exist_ok=True)
BASE_SHA=os.environ.get("BASE_SHA")
assert BASE_SHA and re.fullmatch(r"[0-9a-f]{40}",BASE_SHA)
CSS={n:subprocess.check_output(["git","show",BASE_SHA+":website/"+n],cwd=SITE.parent) for n in ("design-system.css","exam-instructions.css")}
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=str(SITE)))
Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}"
cases=[
 ("nursing-chapter-progress","/nursing-progress/chapters/anatomy-and-physiology/",".progress-dashboard-cards"),
 ("ssc-chapter-progress","/ssc-progress/chapters/ga-geography/",".progress-dashboard-cards"),
 ("railway-progress","/exams.html?exam=railway&progress=1","#progress-page .exam-progress-card-body"),
 ("nursing-chapter-folder","/nursing/anatomy-and-physiology/study/folders/mock-tests-c82b7afd6600984d/","#reader #content .tracked-resource-card"),
 ("ssc-chapter-library","/ssc/chapters/ga-geography/",".ssc-chapter-heading"),
 ("railway-series","/railway/mock-tests/",".exam-series-card"),
 ("nursing-chapter-mock","/nursing/anatomy-and-physiology/mock-tests/mock-01/","#practice[data-view=setup]"),
 ("nursing-learning","/?doc=Chapters/Respiratory-System/MCQs/Day-01-Complete-Respiratory-Anatomy-Physiology.md","#practice[data-view=setup]"),
 ("norcet-full-mock","/norcet/mock-tests/mock-001/","#catalog"),
 ("ssc-full-mock","/ssc/mock-tests/cgl-2026-tier1-mock-01/",".ssc-mock-landing-heading"),
 ("railway-full-mock","/railway/mock-tests/rrb-level1-cen09-2025-cbt-mock-01/",".ssc-mock-landing-heading"),
]
measurements=[]
def check(page,label,variant,viewport,stage,selector=None):
    if selector:
        page.locator(selector).first.wait_for(state="visible",timeout=30000)
    result=page.evaluate("""()=>({viewport:[innerWidth,innerHeight],scroll:[document.documentElement.scrollWidth,document.body.scrollWidth],
      visibleControls:[...document.querySelectorAll('button,select,a')].filter(e=>e.offsetWidth&&e.offsetHeight&&e.closest('#practice,.exam-simulator-shell,dialog,.progress-dashboard-cards,.tracked-resource-card')).map(e=>({text:(e.innerText||e.getAttribute('aria-label')||'').trim().slice(0,80),w:e.getBoundingClientRect().width,h:e.getBoundingClientRect().height})).filter(e=>e.text).slice(0,80)})""")
    measurements.append({"name":label,"variant":variant,"viewport":viewport,"stage":stage,"url":page.url.removeprefix(base),**result})
    if variant=="after":
        assert max(result["scroll"])<=result["viewport"][0]+2,(label,stage,result["scroll"],result["viewport"])
    page.screenshot(path=str(OUT/f"{variant}-{viewport}-{label}-{stage}.png"),animations="disabled")
def targets(page,selector,scope):
    rows=page.locator(selector).evaluate_all("""es=>es.filter(e=>e.offsetWidth&&e.offsetHeight).map(e=>{let r=e.getBoundingClientRect();return {label:(e.innerText||e.getAttribute('aria-label')||'').slice(0,70),h:r.height,w:r.width,x:r.left,right:r.right}})""")
    assert rows,scope
    assert all(r["h"]>=43.5 and r["w"]>=43.5 and r["x"]>=-1 and r["right"]<=page.evaluate('innerWidth')+1 for r in rows), (scope,rows)
def instructions(page,label,variant,viewport):
    dialog=page.locator("dialog.exam-instructions[open]")
    expect(dialog).to_be_visible(timeout=30000)
    check(page,label,variant,viewport,"instructions-1")
    dialog.get_by_role("button",name="Next",exact=True).click()
    maybe=dialog.locator("#exam-instructions-language")
    if maybe.count():
        maybe.select_option("en")
    dialog.get_by_role("checkbox",name="I have read and understood the instructions.").check()
    check(page,label,variant,viewport,"instructions-2")
    if variant=="after":
        assert dialog.evaluate("e=>e.scrollWidth<=e.clientWidth+2"),label
    dialog.get_by_role("button",name="I am ready to begin",exact=True).click()
    expect(dialog).to_have_count(0,timeout=30000)

def chapter_timer_not_obscuring(page):
    # Sticky timer must not obscure the active question heading/stem after entry
    # or keyboard/controller navigation resets the question to its starting view.
    bounds=page.locator("#practice").evaluate("""e=>{const box=s=>e.querySelector(s).getBoundingClientRect().toJSON();return {timer:box('.timed-status'),meta:box('.question-meta'),stem:box('.question-stem')}}""")
    assert bounds["timer"]["bottom"]<=bounds["meta"]["top"]+2 and bounds["timer"]["bottom"]<=bounds["stem"]["top"]+2,bounds

def runner(page,label,variant,viewport):
    if label=="nursing-chapter-mock":
        page.get_by_role("button",name="Start timed practice",exact=True).click()
        active="#practice[data-view=practice]"
        palette=".question-map"
        answers="#practice input[name=quiz-choice]"
        next_label="Next →";prev_label="← Previous"
        submit="Submit test";modal="dialog.submit-dialog[open]";cancel="Keep practising"
        controls="#practice .quiz-controls button,#practice .quiz-controls select,#practice .question-palette button"
        timer=".quiz-timer-ring"
        choices="#practice .practice-body .quiz-option"
    elif label=="norcet-full-mock":
        card=page.locator("#catalog [data-paper]").filter(has=page.get_by_role("heading",name=re.compile(r"Full Mock 0?01\b"))).filter(has=page.get_by_role("button",name="Start Strict Simulation",exact=True))
        expect(card).to_have_count(1)
        card.get_by_role("button",name="Start Strict Simulation",exact=True).click()
        active="#exam.exam-simulator-shell"
        palette=".exam-simulator-palette-disclosure"
        answers="#exam input[name=answer]"
        next_label="Next Question";prev_label="Previous Question"
        submit="Submit Test";modal="dialog.exam-action-dialog[open]";cancel="Cancel"
        controls="#exam .question .buttons button,#exam .palette button"
        timer="#section-ring"
        choices="#exam .choices .choice"
    else:
        if label=="railway-full-mock":
            page.get_by_label("Question language").select_option("en")
        page.get_by_role("button",name="Open Mock Test",exact=True).click()
        active=".ssc-mock-exam"
        palette=".exam-simulator-palette-disclosure"
        answers="input[name=ssc-mock-choice]"
        next_label="Next Question";prev_label="Previous Question"
        submit="Submit Test";modal="dialog.exam-action-dialog[open]";cancel="Cancel"
        controls=".ssc-practice-actions button,.ssc-practice-navigation button,.ssc-mock-controls button,.ssc-mock-palette button"
        timer="#ssc-mock-timer"
        choices=".ssc-mock-question-pane .quiz-option"
    instructions(page,label,variant,viewport)
    expect(page.locator(active)).to_be_visible(timeout=30000)
    if label=="norcet-full-mock":
        assert urlsplit(page.url).path=="/norcet/mock-tests/mock-001/",page.url
    expect(page.locator(timer)).to_be_visible(timeout=30000)
    check(page,label,variant,viewport,"runner")
    if variant=="after":
        targets(page,choices,label+" options")
        if label=="nursing-chapter-mock":chapter_timer_not_obscuring(page)
    first=page.locator(answers).first
    first.check();expect(first).to_be_checked()
    disclosure=page.locator(palette)
    assert disclosure.count()==1,label
    if disclosure.get_attribute("open") is None:
        disclosure.locator("summary").click()
    check(page,label,variant,viewport,"palette")
    if variant=="after":
        # Palette scroll containers intentionally hold off-screen numbers;
        # measure only currently undisclosed horizontal fit and target sizes.
        targets(page,controls,label+" controls")
    if next_label:
        page.get_by_role("button",name=next_label,exact=True).click()
        page.get_by_role("button",name=prev_label,exact=True).click()
    else:
        buttons=disclosure.locator(".palette button")
        buttons.nth(1).click();buttons.first.click()
    expect(page.locator(answers).first).to_be_checked()
    if variant=="after" and label=="nursing-chapter-mock":chapter_timer_not_obscuring(page)
    page.get_by_role("button",name=submit,exact=True).click()
    expect(page.locator(modal)).to_be_visible()
    check(page,label,variant,viewport,"submit-modal")
    if variant=="after":
        assert page.locator(modal).evaluate("e=>e.scrollWidth<=e.clientWidth+2")
        targets(page,modal+" button",label+" submit modal")
    page.locator(modal).get_by_role("button",name=cancel,exact=True).click()
    expect(page.locator(modal)).to_have_count(0)
    expect(page.locator(active)).to_be_visible()

try:
 with sync_playwright() as p:
    browser=p.chromium.launch()
    for variant in ("before","after"):
      for viewport,width,height in (("375",375,812),("desktop",1440,900)):
        for label,route,ready in cases:
          context=browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,device_scale_factor=1)
          def intercept(r):
            url=urlsplit(r.request.url)
            if url.netloc!=urlsplit(base).netloc:
                r.abort();return
            name=url.path.rsplit("/",1)[-1]
            if variant=="before" and name in CSS:
                r.fulfill(body=CSS[name],content_type="text/css");return
            r.continue_()
          context.route("**/*",intercept)
          page=context.new_page()
          try:
            page.clock.set_fixed_time(datetime(2027,1,18,5,30,tzinfo=timezone.utc))
            response=page.goto(base+route,wait_until="domcontentloaded",timeout=30000)
            assert response and response.status==200,(label,route)
            check(page,label,variant,viewport,"entry",ready)
            if variant=="after" and label in ("ssc-full-mock","railway-full-mock"):
                expect(page.get_by_role("heading",level=1)).to_have_count(1)
                expect(page.locator(".ssc-mock-landing-heading h1")).to_be_visible()
                expect(page.locator("[data-paper-fallback]")).to_be_hidden()
                assert page.locator(".ssc-practice-actions button").first.bounding_box()["height"]>=44
            if variant=="after" and label=="nursing-chapter-mock":
                expect(page.locator("#back-top")).to_be_hidden()
                if viewport=="desktop":
                    assert page.locator("#reader>.toolbar a:visible").evaluate_all("links=>links.length>0 && links.every(a=>a.getBoundingClientRect().height>=44)")
            if label=="nursing-chapter-progress":
                expect(page.locator(".progress-dashboard-cards>a")).to_have_count(3)
                assert "mock-tests-c82b7afd6600984d" in page.locator(".progress-dashboard-cards>a[data-progress-focus=mock]").get_attribute("href")
            if label=="ssc-chapter-progress":
                expect(page.locator(".progress-dashboard-cards>*")).to_have_count(3)
                expect(page.locator(".progress-focus-card[data-unavailable=true]")).to_have_count(2)
            # The broad regression exercises real native radio clicks, not forced clicks.
            # Keep a candidate-specific fast check even if the inherited baseline loses hit testing.
            if label=="nursing-learning" and variant=="after":
                page.get_by_role("button",name="Learn with instant feedback").click()
                opt=page.locator('input[name=learn-choice][value=B]')
                expect(opt).to_be_visible()
                opt.check()
                expect(opt).to_be_checked()
                page.get_by_role("button",name="Check answer").click()
                expect(page.locator(".learn-feedback")).to_be_visible()
                check(page,label,variant,viewport,"learning-feedback")
            if label in ("nursing-chapter-mock","norcet-full-mock","ssc-full-mock","railway-full-mock"):
                runner(page,label,variant,viewport)
            print("PASS",variant,viewport,label,page.url.removeprefix(base),flush=True)
          finally:
            context.close()
            (OUT/"geometry.json").write_text(json.dumps(measurements,indent=2))
    browser.close()
finally:
 server.shutdown()
