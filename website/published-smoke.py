"""Verify the actual published UI and exact deployment inventory, not just a local fixture."""
import json
import os
import re
import time
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlencode, urljoin, urlsplit, parse_qs
from playwright.sync_api import sync_playwright, expect

site=Path(__file__).resolve().parent
base=os.environ["SITE_URL"].rstrip("/")+"/"
expected=json.loads((site/"study-metrics.json").read_text(encoding="utf-8"))
audit=json.loads((site/"source-audit.json").read_text(encoding="utf-8"))
commit=expected["sourceCommit"]
assert commit==os.environ["GITHUB_SHA"], "Inventory checkout differs from deployment commit"
chapter=next(c for c in expected["chapters"] if c["id"]=="Nursing-Foundations")
for c in expected["chapters"]:
    for key,total in c["totals"].items():
        assert total==sum(f["slots"] for f in c["records"] if f["category"]==key)
    print("LIVE INVENTORY CHAPTER:",c["id"],json.dumps(c["totals"],sort_keys=True),flush=True)


# The catalog preserves editorial and evidence records for audit history. The
# learner-visible inventory excludes only the same narrowly defined zero-slot
# internal records; derive the exact expected paths independently from the
# trusted checkout, not by calling the implementation under test.
def learner_hidden_resource(path, meta):
    if not re.fullmatch(r"Chapters/[^/]+/.+\.md", path, re.I) or meta.get("slots") != 0 or meta.get("draft") or meta.get("historical"):
        return False
    name = path.rsplit("/", 1)[-1]
    if meta.get("type") == "Research and evidence notes" and path in {
        "Chapters/Infection-Control-and-Microbiology/Concepts/Individual-Topic-Expansion-Audit.md",
        "Chapters/Infection-Control-and-Microbiology/Concepts/Individual-Topic-Coverage-and-Quality-Audit.md",
        "Chapters/Child-Health-Nursing/Concepts/Batch-04-Developmental-and-Family-Care-Audit.md"
    }:
        return True
    if re.fullmatch(r"Chapters/[^/]+/Concepts/(?:[^/]+-)?Individual-Topic-Coverage-Audit\.md", path, re.I):
        return True
    if meta.get("type") == "Study guide" and re.fullmatch(r"Chapters/[^/]+/Concepts/[^/]+-(?:Topic-Coverage-Map|Cross-Chapter-Allocation)\.md", path, re.I):
        return True
    return bool(re.search(r"-Candidate-(?:Checkpoint|Index|Inventory|Review)\.md$|^WORK-CHECKPOINT\.md$|-(?:Original-MCQ-Inventory|Run-\d+-Inventory|\d+-Expansion-Inventory)\.md$|^PR\d+-PR\d+-Initial-Overlap-Allocation-Register\.md$|^Batch-\d+-.+(?:Evidence-Ledger|Corrective-Audit(?:-and-Evidence)?|Curriculum-and-Evidence-Ledger|Evidence-and-Curriculum-Ledger)\.md$|-Mock-?\d+-Evidence-and-Release-Register\.md$|-Past-Paper-Research-Register\.md$", name, re.I))

def learner_theory_paths(resources, scope="Chapters/"):
    return [path for path, meta in resources.items() if path.startswith(scope) and meta["type"] == "Theory" and not meta["draft"] and not learner_hidden_resource(path, meta)]

hidden_paths = {path for path,meta in expected["resources"].items() if learner_hidden_resource(path,meta)}
# A named archive ledger is retained in source but excluded from study inventory.
archive_fixture = "Chapters/Child-Health-Nursing/Concepts/Batch-05-Curriculum-and-Evidence-Ledger.md"
assert archive_fixture in hidden_paths and expected["resources"][archive_fixture]["slots"] == 0
assert "Chapters/Child-Health-Nursing/Concepts/Batch-05A-RBSK-DEIC-Continuity-of-Care.md" in learner_theory_paths(expected["resources"])
assert not learner_hidden_resource("Chapters/Nursing-Management-and-Education/Concepts/04-Quality-Improvement-and-Audit.md", expected["resources"]["Chapters/Nursing-Management-and-Education/Concepts/04-Quality-Improvement-and-Audit.md"])
assert not learner_hidden_resource(archive_fixture, {**expected["resources"][archive_fixture], "slots": 1})
assert not learner_hidden_resource(archive_fixture, {**expected["resources"][archive_fixture], "historical": True})

# The trusted checkout, not the live page, defines required version declarations.
# Keep the fixed required asset set so a missing declaration cannot weaken the gate.
REQUIRED_VERSIONED_ASSETS = {"styles.css","ambient.css","studio.css","design-system.css","studio.js","app.js","titles.js","progress.js","routine.js","study-ui.js","quiz.js","timing.js","media.js","favicon.svg","master-entry.js","learning-insights.css","learning-insights.js","weekly-challenge.js","study-streak.css","study-streak.js","celebration.js"}
THEME_ASSETS = {"theme-presets.js", "theme-presets.css"}
theme_source_assets = {name for name in THEME_ASSETS if (site/name).is_file()}
assert not theme_source_assets or theme_source_assets == THEME_ASSETS, "Partial expected theme assets"
THEME_PRESETS_EXPECTED = theme_source_assets == THEME_ASSETS
if THEME_PRESETS_EXPECTED:
    REQUIRED_VERSIONED_ASSETS |= THEME_ASSETS
theme_menu_js = THEME_PRESETS_EXPECTED and "theme-preset-trigger" in (site/"theme-presets.js").read_text(encoding="utf-8")
theme_menu_css = THEME_PRESETS_EXPECTED and ".theme-preset-trigger" in (site/"theme-presets.css").read_text(encoding="utf-8")
assert theme_menu_js == theme_menu_css, "Expected theme menu assets disagree"
THEME_MENU_EXPECTED = theme_menu_js and theme_menu_css

def overview_filter_target(page):
    # Match the approved design-system rule exactly, not merely viewport width.
    return 36 if page.evaluate("matchMedia('(min-width:900px) and (hover:hover) and (pointer:fine)').matches") else 44

def capture_theme(page):
    if THEME_PRESETS_EXPECTED:
        return page.evaluate("SarkariPeThemes.get().preference")
    return page.evaluate("document.documentElement.dataset.theme")

def apply_test_theme(page, scheme):
    if THEME_PRESETS_EXPECTED:
        page.evaluate("scheme=>SarkariPeThemes.set(scheme==='dark'?'midnight':'sky')",scheme)
    else:
        page.evaluate("theme=>document.documentElement.dataset.theme=theme",scheme)

def restore_test_theme(page, previous):
    if THEME_PRESETS_EXPECTED:
        page.evaluate("preference=>SarkariPeThemes.set(preference)",previous)
    else:
        page.evaluate("theme=>document.documentElement.dataset.theme=theme",previous)

def verify_native_theme_picker(page, selector, old_toggle):
    if THEME_MENU_EXPECTED:
        host=selector.removesuffix(" select")
        picker=page.locator(host+" .theme-preset-trigger")
        menu=page.locator(host+" .theme-preset-menu")
        expect(picker).to_have_count(1)
        expect(picker).to_be_visible()
        expect(page.get_by_role("button",name="Theme",exact=True)).to_have_count(1)
        expect(page.locator(selector)).to_have_count(0)
        expect(page.locator(old_toggle)).to_have_count(0)
        expect(picker).to_have_attribute("aria-haspopup","menu")
        expect(picker).to_have_attribute("aria-expanded","false")
        expect(menu).to_be_hidden()
        assert picker.bounding_box()["width"]==44 and picker.bounding_box()["height"]==44
        header=page.locator("header").first.bounding_box()
        picker.click()
        expect(picker).to_have_attribute("aria-expanded","true")
        expect(menu).to_be_visible()
        expect(menu).to_have_attribute("role","menu")
        expect(menu).to_have_attribute("id",picker.get_attribute("aria-controls"))
        items=menu.locator("[role=menuitemradio]")
        expect(items).to_have_count(7)
        ids=["system","sky","mint","sand","midnight","forest","ember"]
        labels=["System","Sky","Mint","Warm sand","Midnight","Forest dark","Ember Dark"]
        assert items.evaluate_all("els=>els.map(e=>e.dataset.themeOption)")==ids
        for label in labels:
            expect(menu.get_by_role("menuitemradio",name=label,exact=True)).to_have_count(1)
        expect(menu.locator('[role=menuitemradio][aria-checked=true]')).to_have_count(1)
        assert items.evaluate_all("els=>els.every(e=>e.getBoundingClientRect().height>=44)")
        assert menu.evaluate("e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1}")
        assert page.locator("header").first.bounding_box()==header
        items.first.press("Home")
        expect(items.first).to_be_focused()
        items.first.press("End")
        expect(items.last).to_be_focused()
        items.last.press("ArrowDown")
        expect(items.first).to_be_focused()
        items.first.press("Escape")
        expect(menu).to_be_hidden()
        expect(picker).to_be_focused()
        picker.click()
        expect(menu).to_be_visible()
        expect(picker).to_have_attribute("aria-expanded","true")
        # A mobile menu can cover the centre of the heading. Click a genuinely
        # exposed, non-interactive point in main instead of forcing that click.
        exterior=page.evaluate("""()=>{const main=document.querySelector('main'),menu=document.querySelector('.theme-preset-menu:not([hidden])');if(!main||!menu)return null;const a=main.getBoundingClientRect(),b=menu.getBoundingClientRect();for(let y=Math.max(8,a.top+8);y<Math.min(innerHeight-8,a.bottom-8);y+=20)for(let x=Math.max(8,a.left+8);x<Math.min(innerWidth-8,a.right-8);x+=20){if(x>=b.left&&x<=b.right&&y>=b.top&&y<=b.bottom)continue;const e=document.elementFromPoint(x,y);if(e&&main.contains(e)&&!e.closest('a,button,input,select,textarea,label,summary,[role=button],[role=menuitemradio]'))return {x,y}}return null}""")
        assert exterior is not None, "Theme menu must leave a genuinely clickable exterior point"
        page.mouse.click(exterior["x"],exterior["y"])
        expect(menu).to_be_hidden()
        expect(picker).to_have_attribute("aria-expanded","false")
        return picker
    picker=page.locator(selector)
    expect(picker).to_have_count(1)
    expect(picker).to_be_visible()
    expect(page.get_by_role("combobox",name="Theme",exact=True)).to_have_count(1)
    expect(page.locator(old_toggle)).to_have_count(0)
    assert picker.bounding_box()["height"]>=44
    assert picker.locator("option").all_text_contents()==["System","Sky","Mint","Warm sand","Midnight","Forest dark","Ember Dark"]
    assert picker.locator("option").evaluate_all("els=>els.map(e=>e.value)")==["system","sky","mint","sand","midnight","forest","ember"]
    return picker

def theme_control(page, host):
    return page.locator(host+(" .theme-preset-trigger" if THEME_MENU_EXPECTED else " select"))

def select_theme(page, picker, preset):
    if THEME_MENU_EXPECTED:
        picker.click()
        menu=page.locator("#"+picker.get_attribute("aria-controls"))
        expect(menu).to_be_visible()
        option=menu.locator(f'[role=menuitemradio][data-theme-option="{preset}"]')
        option.click()
        expect(option).to_have_attribute("aria-checked","true")
        expect(menu).to_be_hidden()
        expect(picker).to_be_focused()
    else:
        picker.select_option(preset)

def expect_theme_preference(page, host, preset):
    if THEME_MENU_EXPECTED:
        menu=page.locator(host+" .theme-preset-menu")
        expect(menu.locator('[role=menuitemradio][aria-checked=true]')).to_have_count(1)
        expect(menu.locator(f'[role=menuitemradio][data-theme-option="{preset}"]')).to_have_attribute("aria-checked","true")
    else:
        expect(page.locator(host+" select")).to_have_value(preset)

def verify_picker_palette(page, picker, preset, scheme, bg, accent):
    select_theme(page,picker,preset)
    expect(page.locator("html")).to_have_attribute("data-theme-preset",preset)
    expect(page.locator("html")).to_have_attribute("data-theme",scheme)
    actual=page.evaluate("""()=>{const s=getComputedStyle(document.documentElement);return [...['--bg','--accent','--theme-action','--ds-action','--ds-on-action','--ds-action-border'].map(v=>s.getPropertyValue(v).trim().toLowerCase()),s.colorScheme]}""")
    action,on_action,border=("#1766b0","#ffffff","#1766b0") if preset=="sky" else (accent,{"mint":"#ffffff","sand":"#ffffff","midnight":"#15273d","forest":"#162e22","ember":"#29180f"}[preset],accent)
    assert actual==[bg,accent,action,action,on_action,border,scheme], (preset,actual)
    assert page.evaluate("localStorage.getItem('sarkaripe-theme-preset-v1')")==preset
    assert page.evaluate("localStorage.getItem('nursing-theme')")==scheme


class VersionedAssetParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.versions = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script":
            ref = attrs.get("src")
        elif tag == "link" and attrs.get("rel","").lower() in ("stylesheet","icon"):
            ref = attrs.get("href")
        else:
            return
        if not ref:
            return
        url = urlsplit(ref)
        if url.scheme or url.netloc:
            return
        filename = url.path.removeprefix("./")
        if filename not in REQUIRED_VERSIONED_ASSETS:
            return
        assert filename not in self.versions, "Duplicate checked-out asset declaration: " + filename
        versions = parse_qs(url.query, keep_blank_values=True).get("v",[])
        assert len(versions) == 1 and versions[0].strip(), "Invalid checked-out asset version: " + filename
        self.versions[filename] = versions[0]

def checkout_asset_versions(html):
    parser = VersionedAssetParser()
    parser.feed(html)
    parser.close()
    assert set(parser.versions) == REQUIRED_VERSIONED_ASSETS, "Missing checked-out asset declarations: " + str(sorted(REQUIRED_VERSIONED_ASSETS - set(parser.versions)))
    return parser.versions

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
        previous=capture_theme(page)
        try:
            apply_test_theme(page,theme)
            # Read the settled styles; theme changes may be delivered across a render frame.
            page.wait_for_timeout(200)
            styles=cards.evaluate_all("""els=>{const probe=document.createElement('span');document.body.append(probe);probe.style.backgroundColor='var(--paper)';const paper=getComputedStyle(probe).backgroundColor;probe.style.backgroundColor='var(--accent-bg)';const accent=getComputedStyle(probe).backgroundColor;probe.remove();return els.map(e=>{const s=getComputedStyle(e);const primary=e.dataset.actionKind==='continue'||(e.classList.contains('primary-daily')&&!e.closest('.daily-actions').querySelector('[data-action-kind=continue]'));return {kind:e.dataset.actionKind||e.dataset.kind||e.dataset.category||e.dataset.period||'',border:parseFloat(s.borderTopWidth),image:s.backgroundImage,background:s.backgroundColor,expected:primary?accent:paper,tint:s.getPropertyValue('--surface-tint').trim()}})}""")
            assert all(s["border"]<=1 and s["image"]=="none" and s["background"]==s["expected"] for s in styles), (selector,theme,styles)
            assert not distinct or len({s["tint"] for s in styles})==len(styles), (selector,theme,styles)
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")
        finally:
            restore_test_theme(page,previous)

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
        previous=capture_theme(page)
        try:
            apply_test_theme(page,theme)
            assert cards.evaluate_all("""els=>els.every(e=>{const c={quick:'violet',revision:'amber',mistakes:'rose',continue:'green'}[e.dataset.actionKind];const s=getComputedStyle(e);return c&&s.getPropertyValue('--surface-edge').trim()===s.getPropertyValue('--edge-'+c).trim()&&e.scrollWidth<=e.clientWidth+2&&e.getBoundingClientRect().height>=44})""")
            if page.viewport_size["width"]<=600:
                assert cards.evaluate_all("els=>els.every((e,i)=>i===0||e.getBoundingClientRect().top>=els[i-1].getBoundingClientRect().bottom-1)")
        finally:
            restore_test_theme(page,previous)

def verify_inventory_donut(page):
    donut=page.locator(".inventory-donut")
    expect(donut).to_be_visible()
    expect(page.locator(".inventory-distribution")).to_have_count(0)
    assert donut.evaluate("""e=>{const r=e.getBoundingClientRect();const sum=[...document.querySelectorAll('.inventory-tile-count')].reduce((n,x)=>n+Number(x.textContent.replace(/,/g,'')),0);return Math.abs(r.width-r.height)<2&&Number(e.querySelector('.inventory-donut-center strong').textContent.replace(/,/g,''))===sum&&e.querySelector('.inventory-donut-center').scrollWidth<=e.querySelector('.inventory-donut-center').clientWidth+2&&(sum?getComputedStyle(e).backgroundImage.includes('conic-gradient'):e.dataset.empty==='true'&&getComputedStyle(e).backgroundImage==='none')}""")
    assert page.evaluate("""async()=>{const d=await getMetrics(),id=document.querySelector('#progress-chapter').value,rows=d.chapters.filter(c=>!id||c.id===id).flatMap(c=>c.records),seen=new Set(),expected=[];for(const kinds of [['mcq','imported','embedded'],['mock'],['pyq']]){const old=seen.size;for(const r of rows.filter(r=>kinds.includes(r.category)))for(const k of r.questionKeys)seen.add(k);expected.push(seen.size-old)}const displayed=[...document.querySelectorAll('.inventory-tile-count')].map(x=>Number(x.textContent.replace(/,/g,'')));const expectedUnscored=rows.reduce((n,r)=>n+Math.max(0,r.slots-r.scoreable),0);const note=document.querySelector('.inventory-unscored');return expected.join()===displayed.join()&&(expectedUnscored?note?.textContent.startsWith(expectedUnscored.toLocaleString('en-IN')+' '):!note)}""")
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")

def expect_foundation_video_chooser(page, status):
    # The deployed test may run at a GitHub Pages project mount as well as
    # the custom domain root. Derive the exact expected origin and mount
    # from SITE_URL, not from the page or the links under test.
    expect(page.locator("#chapter-videos")).to_be_visible(timeout=30000)
    expected_url=urljoin(base,"nursing/nursing-foundations/?"+urlencode({"videoStatus":status})+"#chapter-videos")
    expect(page).to_have_url(expected_url,timeout=30000)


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
            expect_foundation_video_chooser(other,"all")
            theory_tile=other.locator('#chapter-videos a[data-video-kind="theory"]')
            expect(theory_tile).to_be_visible(timeout=30000)
            assert theory_tile.bounding_box()['height']>=44
            assert other.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")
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
            expect_foundation_video_chooser(metrics_page,"pending")
            study_base=urlsplit(urljoin(base,"nursing/nursing-foundations/study/"))
            for link_kind, href in metrics_page.locator("#chapter-videos a[data-video-kind]").evaluate_all("els=>els.map(a=>[a.dataset.videoKind,a.href])"):
                target=urlsplit(href)
                assert (target.scheme,target.netloc)==(study_base.scheme,study_base.netloc)
                assert target.path.startswith(study_base.path) and target.path!=study_base.path
                assert target.query=="videoStatus=pending"
                assert target.fragment==("reader-concept-videos" if link_kind=="theory" else "reader-practice-videos")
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
            expect_foundation_video_chooser(metrics_page,"pending")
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
    expect_foundation_video_chooser(restored,"pending")
    expected_kinds=restored.evaluate("""async()=>{const d=await getMetrics(),v=d.videoCatalog['Nursing-Foundations'],done=loadVideoDone();return Object.fromEntries(['theory','mcq','pyq'].map(k=>[k,videoCompletionMetrics(v,done,k).pending]).filter(([,count])=>count>0))}""")
    actual_kinds=restored.locator("#chapter-videos [data-video-kind]").evaluate_all("els=>Object.fromEntries(els.map(a=>[a.dataset.videoKind,Number(a.querySelector('[data-video-total]').dataset.videoTotal)]))")
    assert actual_kinds==expected_kinds
    restored.reload()
    expect_foundation_video_chooser(restored,"pending")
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

def start_acknowledged_timed_test(page, trigger, expected_mode=None, exercise_back=False):
    """Exercise the learner-facing two-step gate before any timed attempt starts."""
    snapshot = """()=>Object.fromEntries(Object.keys(localStorage).filter(k=>k.startsWith('nursing-attempt-v1:')||k.startsWith('nursing-master-series-v1:')).sort().map(k=>[k,localStorage.getItem(k)]))"""
    before=page.evaluate(snapshot)
    inactive=page.locator("#exam:visible,.quiz-timer-ring:visible,.quiz-option input:visible")
    expect(inactive).to_have_count(0)
    trigger.click()
    dialog=page.locator("dialog.exam-instructions")
    expect(dialog).to_be_visible()
    expect(dialog.get_by_role("heading",name="General instructions",exact=True)).to_be_visible()
    expect(dialog.get_by_text("Read these before you start. The timer has not started.",exact=True)).to_be_visible()
    expect(inactive).to_have_count(0)
    assert page.evaluate(snapshot)==before, "Opening instructions must not start or replace a timed attempt"
    dialog.get_by_role("button",name="Next",exact=True).click()
    ready_button=dialog.get_by_role("button",name="I am ready to begin",exact=True)
    expect(ready_button).to_be_disabled()
    expect(dialog.get_by_text("Maximum marks",exact=True)).to_be_visible()
    if expected_mode:
        expect(dialog.get_by_role("radio",name=expected_mode,exact=True)).to_be_checked()
        expect(dialog.locator('input[name=exam-instructions-mode][value="strict"]')).to_be_checked()
    if exercise_back:
        dialog.get_by_role("button",name="Previous",exact=True).click()
        expect(dialog.get_by_role("heading",name="General instructions",exact=True)).to_be_visible()
        dialog.get_by_role("button",name="Next",exact=True).click()
        expect(ready_button).to_be_disabled()
        if expected_mode:
            expect(dialog.get_by_role("radio",name=expected_mode,exact=True)).to_be_checked()
            expect(dialog.locator('input[name=exam-instructions-mode][value="strict"]')).to_be_checked()
    expect(inactive).to_have_count(0)
    assert page.evaluate(snapshot)==before, "Reading or navigating instructions must not change a timed attempt"
    assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
    assert dialog.evaluate("e=>e.scrollWidth<=e.clientWidth+2"), "Instructions overflow horizontally"
    acknowledgement=dialog.get_by_role("checkbox",name="I have read and understood the instructions.")
    expect(acknowledgement).not_to_be_checked()
    acknowledgement.check()
    expect(ready_button).to_be_enabled()
    expect(inactive).to_have_count(0)
    assert page.evaluate(snapshot)==before, "Acknowledgement alone must not start a timed attempt"
    ready_button.click()
    expect(dialog).to_have_count(0)


def verify_publication_hold_notice(page, path):
    """Require a neutral notice for an exact held resource or folder alias."""
    page.goto(base+"?"+urlencode({"doc":path,"build":commit}),wait_until="domcontentloaded")
    expect(page.locator("#status")).to_have_text("Temporarily unavailable",timeout=30000)
    expect(page.locator("#reader-title")).to_have_text("Study resource unavailable")
    notice=page.locator("[data-publication-hold=true]")
    expect(notice).to_be_visible()
    expect(notice.locator(":scope > p").first).to_be_visible()
    expect(notice).to_contain_text("This resource is temporarily unavailable while its source or answers are reviewed.")
    expect(notice).to_contain_text("New practice is not available.")
    expect(notice).to_contain_text("Your previous local study records and bookmarks remain saved.")
    expect(page.locator("#reader .reader-layout")).to_be_hidden()
    expect(page.locator("#practice,.quiz-option,.file-card")).to_have_count(0)
    assert page.locator("#source").get_attribute("href") is None, path
    expect(page.locator("meta[name=robots]")).to_have_attribute("content",re.compile(r"\bnoindex\b"))
    back=notice.get_by_role("link",name="Open chapter practice MCQs",exact=True)
    expect(back).to_be_visible()
    assert back.evaluate("(a)=>SarkariPeStudyRoutes.sourceFromURL(new URL(a.href))")=="Chapters/"+path.split("/")[1]+"/MCQs/", path
    return back


def verify_master_series(page, inventory):
    masters=inventory.get("masterSeries", {})
    records=[r for r in masters.get("records", []) if r["profile"]=="norcet-mains-practice"]
    if not records:
        return
    rec=records[0]
    profile=masters["profiles"][rec["profile"]]
    assert profile["questions"]==160 and profile["minutes"]==180 and profile["sections"]==4
    assert profile["sectionQuestions"]==40 and profile["sectionMinutes"]==45 and abs(profile["penalty"]-1/3)<1e-9
    ctx=page.context.browser.new_context(viewport=page.viewport_size, is_mobile=page.viewport_size["width"]<600, has_touch=page.viewport_size["width"]<600)
    try:
        exam=ctx.new_page()
        exam.goto(base+"?library=1", wait_until="domcontentloaded")
        entry=exam.locator("#master-series-entry")
        expect(entry).to_be_visible(timeout=30000)
        entry.click()
        expected_title=f"NORCET 12 · 2027 Mains Full Mock {rec['number']:02d}"
        card=exam.locator("#catalog .card[data-paper="+json.dumps(rec["path"])+"]")
        expect(card).to_have_count(1,timeout=30000)
        expect(card).to_be_visible()
        expect(card.locator(".exam-series-card-title")).to_have_text(expected_title)
        nav=exam.locator(".master-topbar .studio-nav")
        expect(nav).to_be_visible()
        if exam.viewport_size["width"]>=701:
            active=nav.locator(":scope > a[aria-current=page]")
            expect(active).to_be_visible()
            expect(active).to_have_text("Mock series")
            assert active.locator("svg").inner_html()!=nav.get_by_role("link",name="My Progress").locator("svg").inner_html()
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
        # One ordinary weekly window remains the invariant. The explicitly
        # admitted New Year 2027 paper has its own five-day window and may overlap
        # one regular live paper; no other extra live slot is allowed.
        live=weekly.locator(".practice-window[data-practice-phase=live]")
        observed=live.evaluate_all("""els=>({now:Date.now(),regular:els.filter(e=>!e.dataset.practiceSpecial).length,special:els.filter(e=>e.dataset.practiceSpecial).map(e=>({id:e.dataset.practiceId,group:e.dataset.practiceGroup,kind:e.dataset.practiceSpecial}))})""")
        assert observed["regular"]<=1,observed
        special_id="norcet-mains-new-year-2027-special"
        special_slot=exam.evaluate("""({id,now})=>SarkariPePracticeSchedule.state('norcet-mains-practice',id,now)""",{"id":special_id,"now":observed["now"]})
        assert special_slot["scheduled"] and special_slot["special"] and special_slot["eventId"]=="new-year-special-2027",special_slot
        # 1 Jan 11:00 IST through 6 Jan 11:00 IST, exact admitted dates.
        # Do not allow arbitrary additional live papers or change the schedule.
        assert special_slot["start"]==1798781400000 and special_slot["end"]==1799213400000,special_slot
        expected_special=[{"id":special_id,"group":"norcet-mains-practice","kind":"new-year"}] if special_slot["start"]<=observed["now"]<special_slot["end"] else []
        assert observed["special"]==expected_special,observed
        expect(exam.get_by_role("heading",name="Past mocks")).to_be_visible()
        assert exam.locator("#catalog .card[data-paper]").evaluate_all("els=>new Set(els.map(e=>e.dataset.paper)).size===els.length")
        start=card.get_by_role("button",name="Open Mock Test")
        assert start.bounding_box()["height"]>=44 and start.bounding_box()["width"]<180
        assert start.evaluate("e=>{const s=getComputedStyle(e,'::before');return [s.top,s.bottom]}")==["6px","6px"]
        assert start.evaluate("e=>getComputedStyle(e).backgroundColor==='rgba(0, 0, 0, 0)'"), "Full hit area must stay transparent"
        assert exam.locator(".series-overview").evaluate("e=>getComputedStyle(e).backgroundColor")==card.evaluate("e=>getComputedStyle(e).backgroundColor")
        if THEME_PRESETS_EXPECTED:
            picker=verify_native_theme_picker(exam,"#theme-slot select","button#theme")
            verify_picker_palette(exam,picker,"sky","light","#edf6ff","#1766b0")
            assert card.get_by_role("button",name="Open Mock Test").evaluate("e=>getComputedStyle(e,\'::before\').backgroundColor")=="rgb(23, 102, 176)"
            verify_picker_palette(exam,picker,"midnight","dark","#111b2d","#a7ceff")
            assert card.get_by_role("button",name="Open Mock Test").evaluate("e=>getComputedStyle(e,\'::before\').backgroundColor")=="rgb(167, 206, 255)"
            select_theme(exam,picker,"sky")
            exam.reload(wait_until="domcontentloaded")
            expect(card).to_be_visible(timeout=30000)
            expect_theme_preference(exam,"#theme-slot","sky")
            expect(exam.locator("html")).to_have_attribute("data-theme-preset","sky")
        start_acknowledged_timed_test(exam,card.get_by_role("button",name="Start strict simulation"),expected_mode="Strict exam simulation",exercise_back=True)
        expect(exam.locator("#exam")).to_be_visible(timeout=30000)
        expect(nav).to_be_hidden()
        expect(exam.locator("#exam .exam-header strong")).to_have_text("Section 1 of 4")
        expect(exam.locator("#section-ring")).to_be_visible()
        expect(exam.locator("#exam .palette button")).to_have_count(40)
        expect(exam.locator("#exam .result-card")).to_have_count(0)
        keys=exam.evaluate("""async p=>parseBank(await (await fetch('./source-cache/'+p)).text()).items.slice(0,2).map(q=>q.key)""",rec["path"])
        exam.locator("input[name=answer][value="+keys[0]+"]").check()
        exam.wait_for_timeout(200)
        exam.get_by_role("button",name="Next Question",exact=True).click()
        wrong=next(k for k in "ABCD" if k!=keys[1])
        exam.locator("input[name=answer][value="+wrong+"]").check()
        exam.get_by_role("button",name="Mark for Review",exact=True).click()
        key="nursing-master-series-v1:active:"+rec["path"]
        # At the final item, the real NORCET section remains open for its entire
        # allotted window; a clear live countdown and review action replace a dead Next.
        exam.locator("#exam .palette button").last.click()
        expect(exam.locator("#exam .question>p").first).to_have_text("Question 40 of 160")
        expect(exam.locator("#section-end-note")).to_contain_text("Section 2 opens automatically in")
        expect(exam.locator("#section-end-count")).to_have_text("2 / 40 answered · 1 marked for review")
        expect(exam.locator("#section-end-clock")).to_be_visible()
        expect(exam.get_by_role("button",name="Review Section",exact=True)).to_be_enabled()
        expect(exam.get_by_role("button",name="Next Question",exact=True)).to_have_count(0)
        assert exam.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
        exam.get_by_role("button",name="Review Section",exact=True).click()
        expect(exam.locator("#exam .question>p").first).to_have_text("Question 2 of 160")
        expect(exam.locator("#exam .exam-header strong")).to_have_text("Section 1 of 4")
        exam.locator("#exam .palette button").last.click()
        expect(exam.locator("#section-end-note")).to_contain_text("Section 2 opens automatically in")
        exam.evaluate("""k=>{let a=JSON.parse(localStorage.getItem(k));a.lastSeen=a.start+45*60000;localStorage.setItem(k,JSON.stringify(a))}""",key)
        expect(exam.locator("#exam .exam-header strong")).to_have_text("Section 2 of 4",timeout=10000)
        expect(exam.locator("#exam .palette button")).to_have_count(40)
        expect(exam.locator("#exam .palette button").first).to_have_text("41")
        expect(exam.locator("#master-question-heading")).to_be_focused()
        expect(exam.locator("#exam .question>p").first).to_have_text("Question 41 of 160")
        expect(exam.locator("#status")).to_contain_text("Section 2 is open. Earlier sections are locked.")
        expect(exam.get_by_role("button",name="Previous Question",exact=True)).to_be_disabled()
        assert exam.evaluate("document.documentElement.scrollWidth<=window.innerWidth+2")
        exam.evaluate("""k=>{let a=JSON.parse(localStorage.getItem(k));a.lastSeen=a.start+180*60000+1000;localStorage.setItem(k,JSON.stringify(a))}""",key)
        completion=exam.locator("dialog.exam-action-dialog[open]")
        expect(completion.get_by_role("heading",name="Test Completed",exact=True)).to_be_visible(timeout=10000)
        completion.get_by_role("button",name="OK",exact=True).click()
        expect(exam.locator("#results")).to_be_visible(timeout=10000)
        expect(exam.locator("#results .result-title")).to_have_text(expected_title)
        expect(nav).to_be_visible()
        expect(exam.locator("#results")).to_contain_text("Score: 0.67 / 160")
        expect(exam.locator("#results")).to_contain_text("Exam duration: 3h 0m 0s")
        expect(exam.locator("#results")).to_contain_text("Subject performance")
        saved=exam.evaluate("k=>JSON.parse(localStorage.getItem(k))[0]","nursing-master-series-v1:history:"+rec["path"])
        assert saved["timing"]["durationMs"]==180*60000 and len(saved["timing"]["sectionElapsedMs"])==4
        assert len(saved["subjects"])==35 and sum(saved["timing"]["questionMs"].values())>0
        print("Mains simulator: exact paper, negative score, section locks, timed history, subject accuracy and viewport passed",flush=True)
    finally:
        ctx.close()


def verify_mission_goal(page, inventory):
    goal=inventory["missionGoal"]
    master=inventory.get("masterSeries", {})
    active=sum(inventory["totals"][k] for k in ("mcq","mock","pyq","imported","embedded"))+master.get("slots",0)
    records=[r for c in inventory["chapters"] for r in c["records"]]+master.get("records",[])

    # Archived full papers remain retrievable for history but are not active
    # scoreable inventory. Check immutable source-cache bytes on publication.
    active_master={r["path"]:r for r in master.get("records",[])}
    assert len(active_master)==master.get("banks",0)
    for previous in master.get("archives",[]):
        assert previous["archived"] is True and previous["path"] not in active_master
        successor=active_master[previous["successor"]]
        assert previous["number"]==successor["number"] and previous["profile"]==successor["profile"]
        assert previous["path"]!=successor["path"]
        response=page.request.get(base+"source-cache/"+previous["path"])
        assert response.ok and __import__("hashlib").sha256(response.body()).hexdigest()==previous["sourceDigest"]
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

with sync_playwright() as p:
    api=p.request.new_context(timeout=30000)
    for filename,wanted in [("study-metrics.json",expected),("source-audit.json",audit),("title-audit.json",json.loads((site/"title-audit.json").read_text(encoding="utf-8")))]:
        for attempt in range(8):
            try:
                response=api.get(urljoin(base,filename)+"?build="+commit,headers={"Cache-Control":"no-cache"})
                if response.ok and response.json()==wanted:
                    break
            except Exception:
                pass
            time.sleep(4)
        else:
            raise AssertionError("Published JSON does not exactly match deployment snapshot: "+filename)
        print("Published JSON exact readback:",filename,flush=True)
    # Compare public versioned assets with the exact checked-out deployment bytes.
    asset_versions=checkout_asset_versions((site/"index.html").read_text(encoding="utf-8"))
    print("Expected checkout asset versions:",json.dumps(asset_versions,sort_keys=True),flush=True)
    for filename,version in asset_versions.items():
        response=api.get(urljoin(base,filename)+"?v="+version+"&build="+commit,headers={"Cache-Control":"no-cache"})
        assert response.ok and response.body()==(site/filename).read_bytes(), f"Published asset differs: {filename}"
        print("Published versioned asset exact readback:",filename,flush=True)
    # Verify served chapter sources, not just the metadata or a mocked raw response.
    for source in ("Chapters/NORCET-Full-Chapter-Index.md", "Chapters/Respiratory-System/MCQs/Day-01-Complete-Respiratory-Anatomy-Physiology.md", "Chapters/Neurological-System/README.md", "Chapters/Pharmacology/README.md"):
        response=api.get(urljoin(base,"source-cache/"+source)+"?build="+commit,headers={"Cache-Control":"no-cache"})
        assert response.ok and response.body()==(site.parent/source).read_bytes(), "Published chapter source differs: "+source
        print("Published chapter source exact readback:",source,flush=True)
    # Verify exact public holds from the trusted checkout, not a live claim.
    publication_holds=expected["publicationHolds"]
    hold_manifest=json.loads((site.parent/"deployment/publication-holds.json").read_text(encoding="utf-8"))
    held_entries=hold_manifest["entries"]
    held_paths={row["path"] for row in held_entries}
    held_active=[row for row in held_entries if not row.get("draft")]
    held_drafts=[row for row in held_entries if row.get("draft")]
    assert len(held_paths)==len(held_entries)==len(publication_holds["paths"])
    assert set(publication_holds["paths"])==held_paths
    assert set(publication_holds["draftPaths"])=={row["path"] for row in held_drafts}
    assert publication_holds["folderAliases"]==hold_manifest["folderAliases"]
    assert publication_holds["slots"]==sum(row["slots"] for row in held_active)==90
    assert publication_holds["scoreable"]==sum(row["scoreable"] for row in held_active)==30
    assert publication_holds["draftSlots"]==sum(row["slots"] for row in held_drafts)==240
    assert len(held_drafts)==16 and 0<=publication_holds["uniqueStemsExcluded"]<=30
    assert all(r["path"] not in held_paths for c in expected["chapters"] for r in c["records"])
    assert all(r["path"] not in held_paths for r in expected.get("historicalRecords",[]))
    assert any(r["path"].endswith("/Eye-and-ENT-Nursing-Mock-Test-01-120-MCQs.md") and r["slots"]==120 for c in expected["chapters"] for r in c["records"])
    for path in sorted(held_paths):
        for public_path in ("source-cache/"+path,"question-bank-cache/"+path+".json"):
            response=api.get(urljoin(base,public_path)+"?build="+commit,headers={"Cache-Control":"no-cache"})
            assert response.status==404, f"Held resource unexpectedly served ({response.status}): {public_path}"
    print("Published exact holds excluded from inventory and raw/compiled distribution: 90 slots, 30 scoreable, 240 held draft slots",flush=True)
    # Verify the generated presentation index was published from the same parser
    # snapshot, without adding answer keys or a second scoring identity.
    response=api.get(urljoin(base,"question-index/manifest.json")+"?build="+commit,headers={"Cache-Control":"no-cache"})
    assert response.ok, "Question presentation manifest missing"
    manifest=response.json()
    assert manifest["schema"]==1 and manifest["sourceCommit"]==commit
    assert {m["id"] for m in manifest["chapters"]}=={c["id"] for c in expected["chapters"]}
    for m in manifest["chapters"]:
        c=next(c for c in expected["chapters"] if c["id"]==m["id"])
        for kind in ("mcq","pyq"):
            records=[r for r in c["records"] if r["category"]==kind or kind=="mcq" and r["category"]!="pyq" and expected["resources"][r["path"]]["type"]=="Mixed theory and MCQ practice"]
            slots=sum(r["slots"] for r in records);scoreable=sum(r["scoreable"] for r in records)
            assert m["summary"][kind]=={"banks":len(records),"slots":slots,"scoreable":scoreable,"sourceOnlySlots":max(0,slots-scoreable)}, (m["id"],kind)
    response=api.get(urljoin(base,"question-index/Nursing-Foundations.json")+"?build="+commit,headers={"Cache-Control":"no-cache"})
    assert response.ok
    section_index=response.json()
    assert section_index["sourceCommit"]==commit and section_index["chapter"]=="Nursing-Foundations"
    original={r["path"]:r for r in chapter["records"]}
    for records in section_index["sections"].values():
        for indexed in records:
            r=original[indexed["path"]]
            assert indexed["signature"]==r["signature"]
            assert [q["fingerprint"] for q in indexed["questions"]]==r["questionKeys"]
            assert all(set(q)=={"id","fingerprint","position","stem","topic","difficulty"} for q in indexed["questions"])
    print("Published question presentation manifest and exact Foundation fingerprints passed",flush=True)
    api.dispose()
    browser=p.chromium.launch()
    for width,height in [(1440,900),(390,844)]:
        ctx=browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce")
        ctx.route("https://raw.githubusercontent.com/**/*.md", lambda route: route.abort())
        page=ctx.new_page()
        def go(params):
            page.goto(base+"?"+urlencode({**params,"build":commit}),wait_until="domcontentloaded")
        def ready():
            expect(page.locator("#status")).to_have_text(__import__("re").compile(r"^Live source"),timeout=30000)
        def fit():
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2"),"Horizontal overflow"
        # Dedicated personal routes; existing storage and Home panels remain intact.
        personal = ctx.new_page()
        personal.goto(base + "?saved=1")
        # First-paint guard must work even before deferred app initialization.
        if THEME_PRESETS_EXPECTED:
            # New visitors follow OS; old explicit mode still wins without writing the new key.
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
            expect_theme_preference(personal,"#theme","system")
            personal.evaluate("localStorage.setItem('nursing-theme','light')")
            personal.route("**/app.js?*", lambda route: route.abort())
            personal.goto(base + "?resume=1")
            expect(personal.locator("html")).to_have_attribute("data-theme","light")
            expect(personal.locator("html")).to_have_attribute("data-theme-preset","sky")
            expect(personal.locator("html")).to_have_attribute("data-initial-page","inner")
            expect(personal.locator("#home")).to_be_hidden()
            assert personal.evaluate("getComputedStyle(document.documentElement).backgroundColor === 'rgb(237, 246, 255)'")
            expect_theme_preference(personal,"#theme","sky")
            assert personal.evaluate("localStorage.getItem('sarkaripe-theme-preset-v1')===null")
            personal.unroute("**/app.js?*")
            personal.emulate_media(color_scheme="light")
            personal.evaluate("localStorage.setItem('nursing-theme','dark')")
            personal.route("**/app.js?*", lambda route: route.abort())
            personal.goto(base + "?resume=1")
            expect(personal.locator("html")).to_have_attribute("data-theme","dark")
            expect(personal.locator("html")).to_have_attribute("data-theme-preset","midnight")
            expect(personal.locator("html")).to_have_attribute("data-initial-page","inner")
            expect(personal.locator("#home")).to_be_hidden()
            expect_theme_preference(personal,"#theme","midnight")
            assert personal.evaluate("getComputedStyle(document.documentElement).backgroundColor === 'rgb(17, 27, 45)'")
            assert personal.evaluate("localStorage.getItem('sarkaripe-theme-preset-v1')===null")
            personal.unroute("**/app.js?*")
            personal.evaluate("()=>{localStorage.removeItem('nursing-theme');localStorage.removeItem('sarkaripe-theme-preset-v1')}")
        else:
            # A new visitor gets light mode even with a dark operating-system preference.
            personal.emulate_media(color_scheme="dark")
            personal.evaluate("localStorage.removeItem('nursing-theme')")
            personal.route("**/app.js?*", lambda route: route.abort())
            personal.goto(base + "?saved=1")
            expect(personal.locator("html")).to_have_attribute("data-theme","light")
            assert personal.evaluate("getComputedStyle(document.documentElement).backgroundColor === 'rgb(243, 244, 246)'")
            personal.unroute("**/app.js?*")
            personal.goto(base + "?saved=1")
            expect(personal.locator("#saved-page")).to_be_visible(timeout=30000)
            expect(personal.locator("html")).to_have_attribute("data-theme","light")
            personal.evaluate("localStorage.setItem('nursing-theme','dark')")
            personal.route("**/app.js?*", lambda route: route.abort())
            personal.goto(base + "?resume=1")
            expect(personal.locator("html")).to_have_attribute("data-theme","dark")
            expect(personal.locator("html")).to_have_attribute("data-initial-page","inner")
            expect(personal.locator("#home")).to_be_hidden()
            assert personal.evaluate("getComputedStyle(document.documentElement).backgroundColor === 'rgb(20, 23, 29)'")
            personal.unroute("**/app.js?*")
            personal.evaluate("localStorage.removeItem('nursing-theme')")
            personal.emulate_media(color_scheme="light")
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
        assert personal.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")
        expect(personal.locator("#recent .recent-card").first).to_be_visible(timeout=30000)
        assert personal.locator("#recent .recent-card").first.evaluate("a=>SarkariPeStudyRoutes.sourceFromURL(new URL(a.href)).startsWith(\'Chapters/Respiratory-System/\')")
        assert personal.locator("#recent").evaluate("e=>getComputedStyle(e).gridTemplateColumns.split(\' \').length===1"), "Resume should keep a compact reading list"
        assert personal.locator("#recent .recent-card").first.evaluate("e=>e.getBoundingClientRect().height<=170 && e.scrollWidth<=e.clientWidth+2"), "Resume card should fit its compact row"
        personal.evaluate("localStorage.removeItem('nursing-last')")
        personal.close()
        page.goto(base+"?build="+commit+"&exam=nursing")
        expect(page.locator("#daily-study .daily-action").first).to_be_visible(timeout=30000)
        verify_compact_challenges(page)
        verify_daily_palette(page)
        assert page.locator(".hero").evaluate("e=>getComputedStyle(e).animationName==='none'")
        if THEME_PRESETS_EXPECTED:
            picker=verify_native_theme_picker(page,"#theme select","button#theme")
            assert page.locator("#theme").evaluate("e=>getComputedStyle(e).webkitTapHighlightColor==='rgba(0, 0, 0, 0)'")
            for preset,scheme,bg,canvas,accent,root_color in (
                ("sky","light","#edf6ff","#edf6ff","#1766b0","rgb(237, 246, 255)"),
                ("mint","light","#eff7f3","#eaf6ef" if THEME_MENU_EXPECTED else "#f2f7f6","#196550","rgb(234, 246, 239)" if THEME_MENU_EXPECTED else "rgb(242, 247, 246)"),
                ("sand","light","#f8f3e9","#f8f3e9","#825021","rgb(248, 243, 233)"),
                ("midnight","dark","#111b2d","#111b2d","#a7ceff","rgb(17, 27, 45)"),
                ("forest","dark","#14241e","#14241e","#a0e1bc","rgb(20, 36, 30)"),
                ("ember","dark","#151310","#151310","#ffaf75","rgb(21, 19, 16)")):
                verify_picker_palette(page,picker,preset,scheme,bg,accent)
                page.wait_for_function("(color)=>getComputedStyle(document.documentElement).backgroundColor===color",arg=root_color,timeout=3000)
                assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--workspace-canvas').trim().toLowerCase()")==canvas
                if THEME_MENU_EXPECTED:
                    tokens={"sky":("#ffffff","#edf6ff","#dcecff"),"mint":("#f9fefa","#f0faf4","#e0f2e9"),"sand":("#fffcf6","#fff8ec","#f3e7d4"),"midnight":("#1b293d","#17243a","#2b4160"),"forest":("#1d3329","#1a3026","#304e3d"),"ember":("#211e1b","#1c1916","#3f2a20")}
                    paper,nav,tint=tokens[preset]
                    assert page.evaluate("""()=>{const s=getComputedStyle(document.documentElement);return ['--paper','--theme-nav-surface','--accent-bg'].map(v=>s.getPropertyValue(v).trim().toLowerCase())}""")==[paper,nav,tint]
                    assert page.evaluate("""()=>{const resolve=value=>{const p=document.createElement('span');p.style.color=value;document.body.append(p);const r=getComputedStyle(p).color;p.remove();return r};const n=document.querySelector('.studio-nav'),a=n.querySelector('a[aria-current=page]'),card=document.querySelector('#home .performance-period'),button=document.querySelector('#home .hero-actions .cta');return getComputedStyle(n).backgroundColor===resolve('var(--theme-nav-surface)')&&getComputedStyle(a).backgroundColor===resolve('var(--accent-bg)')&&getComputedStyle(a).color===resolve('var(--accent)')&&getComputedStyle(a).borderTopColor===resolve('var(--ds-action-border)')&&getComputedStyle(card).backgroundColor===resolve('var(--paper)')&&getComputedStyle(button,'::before').backgroundColor===resolve('var(--theme-action)')}""")
            page.reload(wait_until="domcontentloaded")
            expect(page.locator("#daily-study .daily-action").first).to_be_visible(timeout=30000)
            picker=verify_native_theme_picker(page,"#theme select","button#theme")
            expect_theme_preference(page,"#theme","ember")
            expect(page.locator("html")).to_have_attribute("data-theme-preset","ember")
            page.emulate_media(color_scheme="light")
            select_theme(page,picker,"system")
            expect(page.locator("html")).to_have_attribute("data-theme-preset","daylight")
            assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--theme-action').trim()")== "#635bff"
            assert page.evaluate("localStorage.getItem('sarkaripe-theme-preset-v1')")=="system"
            page.emulate_media(color_scheme="dark")
            expect(page.locator("html")).to_have_attribute("data-theme-preset","midnight")
            page.emulate_media(color_scheme="light")
            expect(page.locator("html")).to_have_attribute("data-theme-preset","daylight")
            select_theme(page,picker,"sky")
            assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--theme-action').trim()")== "#1766b0"
        else:
            assert page.locator("#theme").evaluate("e=>getComputedStyle(e).webkitTapHighlightColor==='rgba(0, 0, 0, 0)'")
        # Match the same responsive navigation contract as the pre-deploy browser gate.
        assert page.locator(".topbar nav > a, .topbar nav > details > summary").all_text_contents() == (["Home", "Library", "Mock series", "My Progress", "Metrics", "More"] if width <= 700 else ["Home", "Library", "Mock series", "My Progress", "Metrics", "Saved", "Resume"])
        expect(page.locator(".hero-mock-series")).to_have_attribute("href","./norcet/mock-tests/")
        expect(page.locator(".hero-mock-series")).to_be_visible()
        assert page.locator(".hero-mock-series").bounding_box()["height"]>=44
        expect(page.locator("#home > a[href*=master-series]")).to_have_count(0)
        expect(page.locator(".topbar .brand-mark img")).to_have_attribute("src","./favicon.svg?v=3-justmockai")
        expect(page.locator("footer a[href*=study-backup]")).to_have_count(0)
        assert page.locator(".topbar .brand .brand-accent").evaluate("e=>parseFloat(getComputedStyle(e).marginInlineStart)>0 && e.textContent==='AI'")
        page.locator(".studio-find").click()
        expect(page.locator(".studio-search-dialog")).to_be_visible()
        assert page.locator(".studio-search-dialog").bounding_box()["width"]<=min(391,width-19)
        expect(page.locator(".studio-search-box > svg")).to_have_count(0)
        expect(page.locator(".studio-search-box input")).to_be_focused()
        assert page.locator(".studio-search-box button").bounding_box()["height"]>=44
        page.locator(".studio-search-box input").fill("respiratory")
        expect(page.locator(".studio-search-results a[href='./nursing/respiratory-system/']")).to_be_visible()
        expect(page.locator(".studio-search-results a[href*='/nursing/respiratory-system/study/folders/mcqs-']")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.locator(".studio-search-dialog")).to_be_hidden()
        expect(page.locator(".studio-find")).to_be_focused()
        expect(page.locator("#library")).to_be_hidden()
        expect(page.locator("#home #library")).to_have_count(0)
        expect(page.locator("#chapters .chapter")).to_have_count(0)
        for panel_id in ("#recent-panel","#daily-panel","#performance-panel"):
            expect(page.locator(panel_id)).to_have_attribute("open","")
        for panel_id in ("#video-resume-panel","#saved-panel"):
            expect(page.locator(panel_id)).not_to_have_attribute("open","")
            expect(page.locator(panel_id+" > .study-panel-body")).to_be_hidden()
        expect(page.locator(".daily-help")).to_have_count(0)
        for filename,version in asset_versions.items():
            assert page.evaluate("""([name,version])=>[...document.querySelectorAll('script[src],link[rel=stylesheet],link[rel=icon]')].some(e=>{const u=new URL(e.src||e.href);return u.pathname.endsWith('/'+name)&&u.searchParams.get('v')===version})""",[filename,version]), f"Wrong live asset version: {filename}"
        expect(page.locator(".daily-progress-label strong")).to_have_text("0 / 50 MCQs")
        expect(page.locator(".study-day")).to_have_count(7)
        expect(page.locator(".study-day-date")).to_have_count(7)
        assert page.locator(".study-day").evaluate_all("els=>els.map(e=>e.dataset.day).join()===Array.from({length:7},(_,i)=>offsetDay(localDay(),-i)).join()")
        expect(page.locator("#welcome-date")).to_have_text(__import__("re").compile(r"\d{4}"))
        expect(page.locator(".topbar .github-link")).to_have_count(0)
        expect(page.locator(".daily-target strong")).to_have_text("50 MCQs")
        expect(page.locator(".daily-total strong")).to_have_text("0 MCQs")
        expect(page.locator(".daily-goal-select select")).to_have_count(0)
        expect(page.locator("#home-link")).to_have_attribute("aria-current","page")
        expect(page.locator("#library-overview")).to_be_hidden()
        expect(page.locator("#home #library-overview")).to_have_count(0)
        expect(page.locator("#performance-panel")).to_have_attribute("open","")
        expect(page.locator(".performance-period")).to_have_count(3)
        verify_ambient_cards(page,".performance-period",3)
        assert page.locator(".performance-period").evaluate_all("""cards=>{const labels=['Accuracy','Correct','Incorrect','Unanswered'];const rows=cards.map(c=>[...c.querySelectorAll('.period-badge')]);return cards.length===3&&rows.every(r=>r.map(x=>x.querySelector('.period-badge-label').textContent).join('|')===labels.join('|'))&&rows[0].every((x,i)=>rows.every(r=>Math.abs(r[i].getBoundingClientRect().top-x.getBoundingClientRect().top)<2&&Math.abs(r[i].getBoundingClientRect().height-x.getBoundingClientRect().height)<2&&getComputedStyle(r[i]).backgroundColor===getComputedStyle(x).backgroundColor))}""")
        expect(page.locator(".performance-detail")).to_have_count(0)
        expect(page.locator(".performance-period[data-period=daily] .period-accuracy .period-badge-value")).to_have_text("—")
        assert page.locator(".hero").bounding_box()["height"]<=(300 if width<600 else 240)
        assert page.locator("#performance-panel").bounding_box()["y"]>page.locator("#daily-study").bounding_box()["y"]
        assert page.evaluate("()=>{const a=document.querySelector('#performance-panel'),b=document.querySelector('#daily-panel'),w=document.querySelector('#weak-topics-panel'),h=document.querySelector('#test-history-panel');return b.nextElementSibling===a&&!!(a.compareDocumentPosition(w)&Node.DOCUMENT_POSITION_FOLLOWING)&&!!(w.compareDocumentPosition(h)&Node.DOCUMENT_POSITION_FOLLOWING)}")
        expect(page.locator(".daily-week-details")).to_have_attribute("open","")
        expect(page.locator(".study-day.today")).to_be_visible()
        expect(page.locator(".week-highlights .week-highlight")).to_have_count(3)
        verify_ambient_cards(page,".week-highlights .week-highlight",3)
        expect(page.locator(".week-summary-title")).to_have_text("Last 7 days")
        expect(page.locator(".week-breakdown-title")).to_have_text("Day-by-day activity")
        expect(page.locator(".study-week .study-day")).to_have_count(7)
        for theme in ("light","dark"):
            previous=capture_theme(page)
            try:
                apply_test_theme(page,theme)
                assert page.locator(".study-week .study-day, .daily-target, .daily-progress, .daily-week-total").evaluate_all("els=>els.every(e=>parseFloat(getComputedStyle(e).borderTopWidth)<=1)")
                assert page.locator(".study-week .study-day").evaluate_all("els=>els.every(e=>getComputedStyle(e).backgroundImage==='none'&&getComputedStyle(e).boxShadow==='none')")
                assert page.locator(".week-highlight").first.evaluate("e=>getComputedStyle(e).backgroundImage==='none'")
            finally:
                restore_test_theme(page,previous)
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
        print(f"V11.7 compact live overview and weekly disclosure passed at {width}x{height}.",flush=True)
        totals=expected["totals"]
        kinds=("mcq","mock","pyq","imported","embedded")
        total_label=page.evaluate("(n)=>n.toLocaleString('en-IN')",sum(totals[k] for k in kinds))
        expect(page.locator("#home-question-inventory")).to_have_count(0)
        page.locator("#library-link").click()
        expect(page.locator("#library #library-overview")).to_be_visible()
        expect(page.locator("#mcq-total")).to_have_text(total_label)
        for kind in kinds:
            expect(page.locator("#question-count-"+kind)).to_have_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",totals[kind]))
        expect(page.locator("#question-breakdown")).to_be_visible()
        expect(page.locator("#question-breakdown")).not_to_contain_text("practice slots")
        assert page.locator(".stats").bounding_box()["height"]<=(255 if width<600 else 110)
        expect(page.locator("#library .library-toolbar h1")).to_have_text("Nursing chapter library")
        expect(page.locator("#chapters .chapter").first).to_be_visible(timeout=30000)
        assert page.locator("#chapters .chapter-card, #chapters .chapter-links a").evaluate_all("els=>els.length>0&&els.every(e=>parseFloat(getComputedStyle(e).borderTopWidth)<=1)")
        expect(page.locator("#home")).to_be_hidden()
        expect(page.locator("#library-link")).to_have_attribute("aria-current","page")
        assert urlsplit(page.url).path.endswith("/nursing/")
        page.goto(base+"?build="+commit+"#library")
        expect(page.locator("#chapters .chapter").first).to_be_visible(timeout=30000)
        expect(page.locator("#home")).to_be_hidden()
        assert "library=1" in page.url and not page.url.endswith("#library")
        expect(page.locator("#library .library-toolbar h1")).to_have_text("Chapters")
        library_min=overview_filter_target(page)
        expect(page.locator("#library .library-toolbar :is(#library-search-toggle,#library-panel-toggle)")).to_have_count(2)
        assert page.locator("#library .library-toolbar .panel-icon").evaluate_all("""(els,min)=>els.every(e=>{const floor=['library-search-toggle','library-panel-toggle'].includes(e.id)?min:44,r=e.getBoundingClientRect();return r.width>=floor&&r.height>=floor})""",library_min), "Library toolbar targets must follow the exact pointer/viewport policy"
        print(f"V12.5 live dedicated Library and expanded Home passed at {width}x{height}.",flush=True)
        if width<600:
            expect(page.locator("#library-filters")).to_be_hidden()
            assert page.locator(".library-toolbar").bounding_box()["height"]<=60
            page.locator("#library-panel-toggle").click()
            expect(page.locator("#library-results")).to_be_hidden()
            page.locator("#library-search-toggle").click()
            expect(page.locator("#library-results")).to_be_visible()
            expect(page.locator("#library-filters")).to_be_visible()
        if page.locator("#library-filters").is_hidden():
            page.locator("#library-search-toggle").click()
        expect(page.locator(".chapter-card-details[open]")).to_have_count(0)
        page.locator("#search").fill("no matching chapter xyz")
        expect(page.locator("#chapters .empty-state")).to_be_visible()
        page.locator("#clear-library").click()
        expect(page.locator("#chapters .chapter").first).to_be_visible()
        fit()
        # Library entry point: counts and controls must be reachable without using Progress first.
        respiratory=page.locator(".chapter-card").filter(has=page.locator(".chapter strong",has_text="Respiratory System"))
        expect(respiratory.locator(".chapter .resource-question-count")).to_have_count(0)
        expect(respiratory.locator(".primary-chapter-links a[data-study-section=MCQs] .resource-question-count")).to_contain_text("MCQs")
        expect(page.locator(".chapter-card .chapter .resource-question-count")).to_have_count(0)
        for section in ("MCQs","Concepts","Mock-Tests","Previous-Year-Questions"):
            expect(respiratory.locator(f".primary-chapter-links a[data-study-section='{section}']")).to_be_visible()
        if respiratory.locator(".chapter-card-details").get_attribute("open") is None:
            respiratory.locator(".chapter-card-details > summary").click()
        expect(respiratory.locator(".chapter-card-progress")).to_be_visible()
        library_ids=page.locator(".chapter-card .chapter").evaluate_all("els=>els.map(e=>SarkariPeStudyRoutes.sourceFromURL(new URL(e.href)).split('/')[1])")
        assert len(library_ids)==len(set(library_ids)) and set(library_ids)=={c["id"] for c in expected["chapters"]}
        expect(page.locator("#chapter-total")).to_have_text(str(len(library_ids)))
        assert page.locator(".hero-copy").evaluate("e=>getComputedStyle(e).animationName")=="none"
        assert page.locator("#welcome-date").evaluate("e=>e.dateTime===localDay()")
        print(f"V11.5 exact complete chapter inventory and reduced-motion welcome passed at {width}x{height}.",flush=True)
        theory_all=learner_theory_paths(expected["resources"])
        actual_hidden=set(page.evaluate("""async()=>Object.entries((await getMetrics()).resources).filter(([p,m])=>isLearnerHiddenDoc(p,m)).map(([p])=>p)"""))
        assert actual_hidden==hidden_paths, {"missing": sorted(hidden_paths-actual_hidden), "unexpected": sorted(actual_hidden-hidden_paths)}
        expect(page.locator("#theory-total")).to_have_text(str(len(theory_all)))
        for c in page.locator(".chapter-card .primary-chapter-links a[data-study-section=Concepts]").evaluate_all("""els=>els.map(e=>({id:SarkariPeStudyRoutes.sourceFromURL(new URL(e.href)).split('/')[1],text:e.querySelector('.study-tag[data-role=theory-count]')?.textContent,video:e.querySelector('.study-tag[data-kind=video-theory]')?.textContent}))"""):
            n=sum(p.startswith("Chapters/"+c["id"]+"/Concepts/") for p in theory_all)
            v=len({v["id"] for v in expected["videoCatalog"].get(c["id"],[]) if v["kind"]=="theory"})
            if not n and v:
                assert not c.get("text"),c
            else:
                assert c["text"]==f"{n} theory topic{'s' if n!=1 else ''}",c
            if v:
                assert c["video"]==f"{v} YouTube theory lecture{'s' if v!=1 else ''}",c
        expect(respiratory.locator(".chapter-links a[data-study-section=Concepts] .study-tag[data-kind=theory]")).to_be_visible()
        resp=next(c for c in expected["chapters"] if c["id"]=="Respiratory-System")
        def actual_mocks(records,folder):
            return [f for f in records if f["category"]=="mock" and folder in f["path"] and expected["resources"][f["path"]]["type"]=="Mock test" and not expected["resources"][f["path"]]["draft"]]
        resp_mocks=actual_mocks(resp["records"],"/Mock-Tests/")
        expect(respiratory.locator(".primary-chapter-links a[data-study-section=Mock-Tests] .study-tag[data-kind=mock]")).to_have_text(f"{len(resp_mocks)} mock tests · {sum(f['slots'] for f in resp_mocks):,} questions")
        # Every direct Mock Tests tile counts only its folder; MCQ mini mocks remain separately labelled.
        actual=page.locator(".chapter-card .primary-chapter-links a[data-study-section=Mock-Tests]").evaluate_all("""els=>els.map(e=>({id:SarkariPeStudyRoutes.sourceFromURL(new URL(e.href)).split('/')[1],text:e.querySelector('.study-tag[data-kind=mock]')?.textContent||''}))""")
        for item in actual:
            c=next(c for c in expected["chapters"] if c["id"]==item["id"])
            m=actual_mocks(c["records"],"/Mock-Tests/")
            q=sum(f["slots"] for f in m)
            assert item["text"]==f"{len(m)} mock test{'s' if len(m)!=1 else ''} · {q:,} question{'s' if q!=1 else ''}",item
        mini=actual_mocks(resp["records"],"/MCQs/")
        if mini:
            expect(respiratory.locator(".primary-chapter-links a[data-study-section=MCQs] .resource-question-count")).to_contain_text(f"{len(mini)} mini mock{'s' if len(mini)!=1 else ''} · {sum(f['slots'] for f in mini):,} questions")
        assert page.locator(".primary-chapter-links .folder-progress-status:visible").count()==0
        all_full=actual_mocks([f for c in expected["chapters"] for f in c["records"]],"/Mock-Tests/")
        expect(page.locator("#mock-total")).to_have_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",len(all_full)))
        respiratory.get_by_role("link",name="Respiratory System MCQs",exact=True).click()
        ready()
        expect(page.locator("#unified-mcq .unified-pyq-card[data-mode=interactive]").first).to_be_visible()
        expect(page.locator("#focus-study")).to_be_hidden()
        collection_focus=page.locator("#unified-mcq .collection-reader-toolbar button[aria-pressed]")
        expect(collection_focus).to_have_count(1)
        collection_focus.click()
        expect(page.locator("#focus-study")).to_have_attribute("aria-pressed","true")
        collection_focus.click()
        expect(page.locator("#focus-study")).to_have_attribute("aria-pressed","false")
        expect(page.locator(".unified-mcq-resources")).not_to_have_attribute("open","")
        page.locator(".unified-mcq-resources > summary").click()
        sample="Chapters/Respiratory-System/MCQs/Day-01-Complete-Respiratory-Anatomy-Physiology.md"
        bank=page.locator(".tracked-resource-card").filter(has=page.locator(".file-card strong",has_text="Day 1 — Respiratory Anatomy & Physiology")).first
        expect(bank.locator(".file-count")).to_have_text("44 questions")
        expect(bank.locator(".study-tag[data-role=type]")).to_have_text("MCQ practice")
        expect(bank.locator(".study-tag[data-role=status]")).to_have_text("Not started")
        bank.locator("input[type=checkbox]").check()
        expect(bank.locator(".study-tag[data-role=status]")).to_have_text("Completed")
        expect(bank.locator(".tracked-resource-line strong")).to_have_text("100%")
        assert page.evaluate("(p)=>loadCompletion()[p].slots",sample)==44
        # Marks from any study list must count toward the daily home goal immediately.
        page.goto(base+"?build="+commit+"&exam=nursing")
        expect(page.locator(".daily-progress-label strong")).to_have_text("44 / 50 MCQs",timeout=30000)
        expect(page.locator(".daily-count-breakdown")).to_contain_text("0 answered here")
        expect(page.locator(".daily-count-breakdown")).to_contain_text("44 more marked done")
        expect(page.locator(".study-day.today strong")).to_have_text("44")
        expect(page.locator("#daily-study h2")).to_have_text("Almost there!")
        expect(page.locator(".daily-progress-label")).to_contain_text("6 remaining")
        expect(page.locator(".daily-total strong")).to_have_text("44 MCQs")
        # Marked completion and an actual answer in the same bank do not count twice.
        go({"doc":sample})
        ready()
        expect(page.locator("#content .difficulty-label[data-level=easy]").first).to_be_visible()
        expect(page.get_by_role("button",name="Start timed practice")).to_have_attribute("data-ui-icon","timer")
        assert page.get_by_role("button",name="Start timed practice").bounding_box()["height"]>=44
        page.get_by_role("button",name="Learn with instant feedback").click()
        page.locator("input[name=learn-choice][value=B]").check()
        page.get_by_role("button",name="Check answer").click()
        page.once("dialog",lambda d:d.accept())
        page.get_by_role("button",name="Exit learning").click()
        page.goto(base+"?build="+commit+"&exam=nursing")
        expect(page.locator(".daily-progress-label strong")).to_have_text("44 / 50 MCQs",timeout=30000)
        expect(page.locator(".daily-count-breakdown")).to_contain_text("1 answered here")
        expect(page.locator(".daily-count-breakdown")).to_contain_text("43 more marked done")
        # Home recent cards are navigation-only; full completion controls remain on Resume.
        if page.locator("#recent-panel").get_attribute("open") is None:
            page.locator("#recent-panel > summary").click()
        expect(page.locator("#recent .recent-card").first).to_be_visible()
        expect(page.locator("#home .recent-entry input, #home .recent-labels")).to_have_count(0)
        go({"resume":"1"})
        expect(page.locator("#resume-page")).to_be_visible()
        expect(page.locator("#recent-panel .personal-preview-link")).to_have_count(0)
        expect(page.locator("#resume-page [data-pending-videos], #recent .resource-question-count")).to_have_count(0)
        recent=page.locator("#recent .tracked-resource-card").filter(has=page.locator("a[href*='/day-01-complete-respiratory-anatomy-physiology-']")).first
        expect(recent.locator("input[type=checkbox]")).to_be_checked()
        recent.locator("input[type=checkbox]").uncheck()
        page.goto(base+"?build="+commit+"&exam=nursing")
        expect(page.locator(".daily-progress-label strong")).to_have_text("1 / 50 MCQs")
        go({"resume":"1"})
        recent.locator("input[type=checkbox]").check()
        page.goto(base+"?build="+commit+"&exam=nursing")
        expect(page.locator(".daily-progress-label strong")).to_have_text("44 / 50 MCQs")
        # Verify unmark/reset without corrupting the subsequent existing regression.
        go({"doc":sample.rsplit("/",1)[0]+"/"})
        ready()
        expect(bank.locator("input[type=checkbox]")).to_be_checked()

        page.reload()
        ready()
        expect(bank.locator("input[type=checkbox]")).to_be_checked()
        go({"doc":sample})
        ready()
        expect(page.locator("#reader-completion input")).to_be_checked()
        expect(page.locator(".quiz-bank-progress-line strong").last).to_have_text("100%")
        go({"progress":"1","chapter":"Respiratory-System"})
        expand_folders(page,"progress","mcq")
        metric=page.locator(".completion-resource").filter(has=page.locator(f'input[data-progress-path="{sample}"]')).first
        expect(metric.locator("input[type=checkbox]")).to_be_checked()
        expect(metric.locator(".completion-reset")).to_have_count(0)
        metric.locator("input[type=checkbox]").uncheck()
        expect(metric.locator("input[type=checkbox]")).not_to_be_checked()
        page.once("dialog",lambda d:d.accept())
        page.locator(".completion-chapter-actions .completion-reset").click()
        expect(metric.locator(".completion-question-label strong")).to_have_text("0% covered")
        page.goto(base+"?build="+commit+"&exam=nursing")
        expect(page.locator(".daily-progress-label strong")).to_have_text("1 / 50 MCQs",timeout=30000)
        expect(page.locator(".daily-count-breakdown")).to_contain_text("0 more marked done")
        print(f"Daily manual mark, existing answer deduplication and reset verified at {width}x{height}.",flush=True)
        go({"doc":"Chapters/Respiratory-System/README.md"})
        ready()
        expect(page.locator("#resource-subtitle .resource-question-count")).to_have_count(0)
        primary=page.locator('nav.chapter-destination-list[aria-label="Study this chapter"]')
        expect(primary).to_have_count(1)
        expect(primary.locator("a[data-study-section=MCQs] .resource-question-count")).to_contain_text("MCQs")
        expect(primary).to_be_visible()
        videos=page.locator('#chapter-videos[aria-label="Chapter YouTube videos"] > .chapter-destination-list')
        expect(videos).to_have_count(1)
        expect(videos).to_be_visible()
        expect(page.locator("#reader-sections-panel")).to_be_hidden()
        expect(page.locator("#content h1:visible")).to_have_count(0)
        expect(page.locator(".chapter-topic-disclosure")).to_have_attribute("open","")
        expect(page.locator(".compact-index input[type=search]")).to_be_hidden()
        page.locator(".compact-index .inline-search-toggle").click()
        page.locator(".compact-index input[type=search]").fill("Respiratory Anatomy")
        expect(page.locator(".index-resource-group[open]")).to_have_count(0)
        page.locator(".index-resource-group[data-kind=mcq]>summary").click()
        index=page.locator('.compact-index .index-resource-group[data-kind=mcq] .tracked-resource-card').filter(has=page.locator(f'input[data-progress-path="{sample}"]'))
        expect(index).to_have_count(1)
        expect(index).to_be_visible()
        expect(index.locator(".resource-question-count")).to_contain_text("44 MCQs")
        index.locator("input[type=checkbox]").check()
        expect(index.locator(".tracked-resource-line strong")).to_have_text("100%")
        index.locator("input[type=checkbox]").uncheck()
        expect(index.locator(".tracked-resource-line strong")).to_have_text("0%")
        fit()
        print(f"Library, directory, compact index, reader and Metrics synchronized completion controls and inventory counts passed at {width}x{height}.",flush=True)
        go({"progress":"1","chapter":chapter["id"]})
        expect(page.locator(".completion-stat").first).to_be_visible(timeout=30000)
        expect(page.locator("#progress-filter-toggle")).to_have_attribute("aria-expanded","false")
        expect(page.locator("#progress-filter-panel")).to_be_hidden()
        page.locator("#progress-filter-toggle").click()
        expect(page.locator("#progress-chapter")).to_be_visible()
        expect(page.locator(".completion-stat").first.locator("strong")).to_have_text("0%")
        expect(page.locator(".completion-chapter").first).not_to_have_attribute("open","")
        expand_chapter(page,"progress")
        verify_video_folders(page)
        # Restore the chapter view for the existing completion checks.
        expand_chapter(page,"progress")
        expect(page.locator(".completion-category[open]")).to_have_count(0)
        for section in ["theory","mcq","mock","pyq"]:
            expect(page.locator(f".completion-category[data-kind={section}]")).to_have_count(1)
        expect(page.locator(".completion-resource")).to_have_count(0)
        for kind in ("theory","mcq","mock","pyq"):
            group=page.locator(f".completion-category[data-kind={kind}]")
            summary=group.locator(":scope > summary")
            assert summary.bounding_box()["height"]>=44
            summary.click()
            expect(page.locator(".completion-category[open]")).to_have_count(1)
            expect(group.locator(".completion-resource").first).to_be_visible()
            assert group.locator(".completion-resource input").evaluate_all("(els,k)=>els.every(e=>studyFolderKind(progressCatalog.find(r=>r.path===e.dataset.progressPath)?.kind)===k)",kind)
            summary.click()
        page.locator("#progress-kind").select_option("mcq")
        expand_folders(page,"progress","mcq")
        expect(page.locator(".completion-category[data-kind=theory]")).to_have_count(0)
        first=page.locator(".completion-resource").first
        expect(first).to_be_visible()
        first.locator("input[type=checkbox]").check()
        expect(page.locator(".completion-resource").first.locator("input")).to_be_checked()
        expect(page.locator(".completion-resource").first.locator(".completion-question-label strong")).to_have_text("100% covered")
        page.reload()
        expect(page.locator(".completion-chapter").first).not_to_have_attribute("open","")
        expand_folders(page,"progress","mcq")
        expect(page.locator(".completion-resource input:checked").first).to_be_visible(timeout=30000)
        expect(page.locator("#progress-filter-toggle")).to_have_attribute("aria-expanded","false")
        expect(page.locator("#progress-filter-panel")).to_be_hidden()
        page.locator("#progress-filter-toggle").click()
        expect(page.locator("#progress-filter")).to_be_visible()
        page.locator("#progress-filter").select_option("done")
        expand_folders(page,"progress","mcq")
        expect(page.locator(".completion-resource")).to_have_count(1)
        expect(page.locator(".completion-resource .completion-reset")).to_have_count(0)
        # Done-filtered rows leave the DOM synchronously after a real checkbox click.
        # Playwright uncheck() expects the same element to remain, so assert the
        # initial checked state, click, then verify both removal and saved state.
        done_checkbox=page.locator(".completion-resource input[type=checkbox]")
        expect(done_checkbox).to_be_checked()
        done_path=done_checkbox.get_attribute("data-progress-path")
        done_checkbox.click()
        expect(page.locator(".completion-resource")).to_have_count(0)
        assert page.evaluate("p=>!completionState(progressCatalog.find(r=>r.path===p),loadCompletion(),loadRoutine()).done",done_path),"Done toggle must persist as not completed"
        expect(page.locator(".completion-stat").first.locator("strong")).to_have_text("0%")
        fit()
        page.locator("#progress-filter").select_option("")
        page.locator("#progress-kind").select_option("mock")
        expand_folders(page,"progress","mock")
        mock=page.locator(".completion-resource").first
        expect(mock).to_be_visible()
        page.evaluate("()=>{window.__progressStableNode=document.querySelector(\".completion-resource input\");}")
        mock.locator("input[type=checkbox]").check()
        expect(page.locator(".completion-resource input:checked").first).to_be_visible()
        assert page.evaluate("()=>document.querySelector(\".completion-resource input\")===window.__progressStableNode"),"Unfiltered completion must preserve input DOM identity"
        mock.locator("input[type=checkbox]").uncheck()
        expect(mock.locator("input[type=checkbox]")).not_to_be_checked()
        mock.locator("input[type=checkbox]").check()
        page.once("dialog",lambda d:d.accept())
        page.get_by_role("button",name="Reset chapter progress",exact=True).click()
        expect(page.locator(".completion-resource input:checked")).to_have_count(0)
        print(f"Published completion tracker {width}x{height}: mark done, coverage, reload, filtering and reset passed.",flush=True)
        go({"metrics":"1","chapter":chapter["id"]})
        expect(page.locator("#metrics-totals .metric-tile")).to_have_count(5,timeout=30000)
        verify_ambient_cards(page,"#metrics-totals .metric-tile",5)
        verify_mission_goal(page,expected)
        verify_master_series(page,expected)
        expect(page.locator(".mock-draft-total")).to_have_count(0)
        expect(page.locator("#metrics-method")).to_have_count(0)
        expect(page.locator("#metrics-chapter")).to_have_value(chapter["id"])
        expect(page.locator("#metrics-list")).to_have_count(0)
        expect(page.locator(".metric-chapter")).to_have_count(0)
        expect(page.locator('#metrics-totals [data-category=mcq] strong')).to_have_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",sum(r["scoreable"] for r in chapter["records"] if r["category"] in ("mcq","imported","embedded"))))
        expect(page.locator("#metrics-filter-panel")).to_be_hidden()
        page.locator("#metrics-filter-toggle").click()
        expect(page.locator("#metrics-chapter")).to_be_visible()
        page.locator("#metrics-chapter").select_option("")
        verify_mission_goal(page,expected)
        expect(page.locator('#metrics-totals [data-category=mcq] strong')).to_have_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",sum(r["scoreable"] for c in expected["chapters"] for r in c["records"] if r["category"] in ("mcq","imported","embedded"))))
        reading_slots=sum(expected["totals"][k] for k in ("mcq","imported","embedded"))-sum(r["scoreable"] for c in expected["chapters"] for r in c["records"] if r["category"] in ("mcq","imported","embedded"))
        if reading_slots: expect(page.locator('#metrics-totals [data-category=mcq] .practice-reading-slots')).to_have_text(page.evaluate("(n)=>countPhrase(n,'reading-only question slot')",reading_slots))
        else: expect(page.locator('#metrics-totals [data-category=mcq] .practice-reading-slots')).to_have_count(0)
        page.locator("#metrics-chapter").select_option(chapter["id"])

        mocks=[f for f in chapter["records"] if f["category"]=="mock" and f["slots"] and "/Mock-Tests/" in f["path"] and expected["resources"][f["path"]]["type"]=="Mock test" and not expected["resources"][f["path"]]["draft"]]
        theory=learner_theory_paths(expected["resources"], "Chapters/"+chapter["id"]+"/")
        practice_records=[r for r in chapter["records"] if r["category"] in ("mcq","imported","embedded")]
        practice_scoreable=sum(r["scoreable"] for r in practice_records)
        practice_reading=sum(r["slots"]-r["scoreable"] for r in practice_records)
        assert practice_scoreable+practice_reading==sum(chapter["totals"][k] for k in ("mcq","imported","embedded"))
        expected_values=page.evaluate("(values)=>values.map(n=>n.toLocaleString('en-IN'))",[len(theory),len({v["id"] for v in expected["videoCatalog"].get(chapter["id"],[])}),practice_scoreable,len(mocks),chapter["totals"]["pyq"]])
        assert page.locator("#metrics-totals .metric-tile").evaluate_all("els=>els.map(e=>e.dataset.category)")==["theory","videos","mcq","mock","pyq"]
        if practice_reading:
            expect(page.locator('#metrics-totals [data-category=mcq] .practice-reading-slots')).to_have_text(page.evaluate("(n)=>countPhrase(n,'reading-only question slot')",practice_reading))
        else:
            expect(page.locator('#metrics-totals [data-category=mcq] .practice-reading-slots')).to_have_count(0)
        mock_slots=sum(f["slots"] for f in mocks)
        expect(page.locator(".mock-question-total")).to_have_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",mock_slots)+(" question" if mock_slots==1 else " questions"))
        assert page.locator(".metric-tile strong").all_text_contents()==expected_values
        assert page.locator("#study-history-year option").count()>=5
        go({"progress":"1","chapter":chapter["id"]})
        expect(page.locator(".progress-inventory .inventory-donut-center strong")).to_have_text(page.evaluate("(n)=>n.toLocaleString('en-IN')",len(set(k for r in chapter["records"] for k in r["questionKeys"]))))
        expect(page.locator(".inventory-note, .video-library-note")).to_have_count(0)
        expect(page.locator("#progress-summary")).not_to_contain_text("completion excludes drafts")
        expand_folders(page,"progress","theory")
        theory_cards=page.locator(".completion-category[data-kind=theory] .completion-resource")
        expect(theory_cards).to_have_count(len(theory))
        actual_theory=theory_cards.locator("a").evaluate_all("els=>els.map(e=>SarkariPeStudyRoutes.sourceFromURL(new URL(e.href)))")
        assert set(actual_theory)==set(theory)
        if theory:
            go({"doc":theory[0]})
            ready()
            if width<=600:
                page.locator("#reader-panel-toggle-0").click()
            expect(page.locator("#sections a[data-study-section=Concepts] [data-role=theory-count]")).to_be_visible()
            expect(page.locator("#resource-subtitle [data-role=theory-count]")).to_have_text("1 theory topic · 0 done")
            page.locator("#reader-completion input[type=checkbox]").check()
            expect(page.locator("#resource-subtitle [data-role=theory-count]")).to_have_text("1 theory topic · 1 done")
            page.locator("#reader-completion input[type=checkbox]").uncheck()
            go({"metrics":"1","chapter":chapter["id"]})
            expect(page.locator(".theory-metric-completed")).to_contain_text("0 completed")
        go({"metrics":"1","chapter":chapter["id"]})
        expect(page.locator(".theory-metric-completed")).to_contain_text("0 completed")
        print(f"Theory inventory, exact topic destinations and live completion count passed at {width}x{height}.",flush=True)
        assert page.locator(".metric-tile").first.evaluate("(e)=>getComputedStyle(e).animationName==='none'")
        fit()
        go({"doc":"Chapters/Respiratory-System/Concepts/"})
        ready()
        verify_compact_theory_card(page)
        fit()

        go({"doc":"Chapters/Nursing-Foundations/README.md"})
        ready()
        primary=page.locator('nav.chapter-destination-list[aria-label="Study this chapter"]')
        expect(primary).to_have_count(1)
        expect(primary).to_be_visible()
        videos=page.locator('#chapter-videos[aria-label="Chapter YouTube videos"] > .chapter-destination-list')
        expect(videos).to_have_count(1)
        expect(videos).to_be_visible()
        for folder in ("MCQs","Concepts","Mock-Tests","Previous-Year-Questions"):
            expect(primary.locator(f"[data-study-section='{folder}']")).to_be_visible()
        expect(page.locator("#reader-sections-panel")).to_be_hidden()
        expect(page.locator(".chapter-topic-disclosure")).to_have_attribute("open","")
        expect(page.locator(".compact-index")).to_be_visible()
        filter_button=page.locator(".chapter-topic-disclosure .inline-search-toggle")
        assert filter_button.bounding_box()["height"]>=44
        assert filter_button.evaluate("e=>Math.abs(e.getBoundingClientRect().top-e.closest('.chapter-topic-disclosure').querySelector('summary').getBoundingClientRect().top)<8")
        expect(page.locator(".index-resource-group[open]")).to_have_count(0)
        expect(page.locator(".outline-card")).not_to_have_attribute("open","")
        expect(page.locator("#original-index")).not_to_have_attribute("open","")
        for kind in ("theory","mcq","mock","pyq"):
            group=page.locator(f".index-resource-group[data-kind={kind}]")
            expect(group).to_have_count(1)
            summary=group.locator(":scope > summary")
            assert summary.bounding_box()["height"]>=44
            summary.click()
            expect(page.locator(".index-resource-group[open]")).to_have_count(1)
            expect(group.locator(".index-link-list")).to_be_visible()
            summary.click()
        outline_control="#reader-panel-toggle-1" if width<=600 else ".outline-card > summary"
        for selector in ("#original-index > summary",outline_control):
            assert page.locator(selector).bounding_box()["height"]>=44
        print(f"Published V11.8 closed and isolated folders and 44px targets passed at {width}x{height}.",flush=True)
        if width<600:
            expect(page.locator(".outline-card")).not_to_have_attribute("open","")
            page.locator("#reader-panel-toggle-1").click()
            expect(page.locator(".outline-card")).to_have_attribute("open","")
            page.locator("#reader-panel-toggle-1").click()
        page.locator("#original-index > summary").click()
        expect(page.locator("#original-index")).to_have_attribute("open","")
        assert page.locator("#original-index a[href]").count()>0
        fit()
        # Mixed source documents must appear in MCQ practice, not the Theory folder.
        mixed_prefix="Chapters/Cardiovascular-System/Concepts/"
        mixed_names=("Cardiovascular-System-Master-Guide.md","Extra-High-Yield-Concepts-and-MCQs.md")
        go({"doc":mixed_prefix})
        ready()
        for name in mixed_names:
            expect(page.locator(".file-card[href='"+page.evaluate("p=>SarkariPeStudyRoutes.nativeHref(p)",mixed_prefix+name)+"']")).to_have_count(0)
        mixed_notes=page.locator("#reader-theory-notes")
        if mixed_notes.count():
            expect(mixed_notes).not_to_have_attribute("open","")
            mixed_notes.locator(":scope > summary").click()
        expect(page.locator(".file-card").first).to_be_visible()
        go({"doc":"Chapters/Cardiovascular-System/MCQs/"})
        ready()
        mcq=page.locator("#unified-mcq")
        expect(mcq.locator(".unified-pyq-card[data-mode=interactive]").first).to_be_visible()
        assert mcq.locator(".unified-pyq-card").count()<=12
        expect(mcq.locator(".unified-mcq-resources")).not_to_have_attribute("open","")
        mcq.locator(".unified-mcq-resources > summary").click()
        for name in mixed_names:
            expect(page.locator(".file-card[href='"+page.evaluate("p=>SarkariPeStudyRoutes.nativeHref(p)",mixed_prefix+name)+"']")).to_be_visible()
        go({"doc":mixed_prefix+mixed_names[0]})
        ready()
        expect(page.locator("#reader-kind")).to_have_text("MCQ practice · includes theory notes")
        expect(page.locator("#reader-kind")).to_have_attribute("data-kind","mcq")
        expect(page.locator("#sections [aria-current=page]")).to_have_attribute("data-study-section","MCQs")
        expect(page.locator("#practice")).to_be_attached()
        expect(page.locator("#content h1")).to_contain_text("Cardiovascular System")
        assert page.evaluate("""async()=>{const d=await getMetrics();return Object.values(d.resources).every(m=>m.type!=='Theory'||!m.slots)}""")
        fit()
        go({"doc":"Chapters/Renal-and-Urinary-System/Concepts/Acute-Kidney-Injury.md"})
        ready()
        expect(page.locator("#practice")).to_have_count(0)
        expect(page.locator("#content h1")).to_be_visible()
        print("Mixed guides isolated from Theory; original reader path and interactive practice retained.",flush=True)
        # Published section isolation at both desktop and mobile viewports.
        for scoped_path,kind in [
            ("Chapters/Nursing-Foundations/MCQs/Nursing-Foundations-Topic-Wise-MCQ-Index.md","mcq"),
            ("Chapters/Nursing-Foundations/Mock-Tests/Nursing-Foundations-Mock-Test-Plan.md","mock"),
            ("Chapters/Nursing-Foundations/Previous-Year-Questions/Nursing-Foundations-Previous-Year-Questions-Index.md","pyq"),
        ]:
            go({"doc":scoped_path})
            ready()
            expect(page.locator(".compact-index")).to_have_attribute("data-scope",kind)
            expect(page.locator(".index-resource-group")).to_have_count(1)
            expect(page.locator(".index-resource-group")).to_have_attribute("data-kind",kind)
            expect(page.locator("#original-index")).not_to_have_attribute("open","")
            group=page.locator(".index-resource-group")
            group.locator(":scope > summary").click()
            assert group.locator(".index-link-list a[href]").evaluate_all("(els,kind)=>els.every(a=>{const p=SarkariPeStudyRoutes.sourceFromURL(new URL(a.href));return p&&indexLinkKind(p,getResourceMeta(p))===kind})",kind), scoped_path
            fit()
            print("Published active section scope passed:",scoped_path,kind,flush=True)
        # This precise legacy external index is held, not an active study scope.
        held_index="Chapters/Respiratory-System/External-Practice-MCQs/README.md"
        assert held_index in publication_holds["paths"]
        back=verify_publication_hold_notice(page,held_index)
        back.click()
        ready()
        assert page.evaluate("SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)")=="Chapters/Respiratory-System/MCQs/"
        expect(page.locator("#unified-mcq")).to_be_visible()
        expect(page.locator('a[href*="/medical-surgical-test-01-imported-60-"]')).to_have_count(0)
        fit()
        map_path="Chapters/Anatomy-and-Physiology/Concepts/Anatomy-and-Physiology-Topic-Coverage-Map.md"
        go({"doc":map_path})
        ready()
        assert page.evaluate("SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)")=="Chapters/Anatomy-and-Physiology/Concepts/"
        expect(page.locator(".file-card[href='"+page.evaluate("p=>SarkariPeStudyRoutes.nativeHref(p)",map_path)+"']")).to_have_count(0)
        expect(page.locator("#original-index")).to_have_count(0)
        expect(page.locator("#reader-concept-videos")).to_be_visible()
        videos=page.locator("#reader-concept-videos")
        expect(videos).to_have_attribute("open","")
        verify_video_row_geometry(videos.locator(".progress-video-item").first)
        videos.locator(":scope > summary").click()
        expect(videos.locator(".video-watch-link").first).to_be_hidden()
        videos.locator(":scope > summary").click()
        fit()
        go({"doc":"Chapters/Child-Health-Nursing/Concepts/"})
        ready()
        assert archive_fixture not in page.locator(".file-card[href]").evaluate_all("els=>els.map(a=>SarkariPeStudyRoutes.sourceFromURL(new URL(a.href)))")
        go({"doc":archive_fixture})
        ready()
        assert page.evaluate("p=>SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)===p&&isArchivalEvidenceDoc(p)&&!isEditorialCoverageMap(p)", archive_fixture)
        expect(page.locator("#content h1").first).to_contain_text("evidence and curriculum checkpoint")
        expect(page.locator("#content")).to_contain_text("Publication gates")
        for evidence_path,phrase in (
            ("Chapters/Infection-Control-and-Microbiology/Concepts/Individual-Topic-Expansion-Audit.md","provisional working inventory"),
            ("Chapters/Infection-Control-and-Microbiology/Concepts/Individual-Topic-Coverage-and-Quality-Audit.md","structural check"),
            ("Chapters/Child-Health-Nursing/Concepts/Batch-04-Developmental-and-Family-Care-Audit.md","Actual corrections")
        ):
            folder=evidence_path.rsplit("/",1)[0]+"/"
            go({"doc":folder})
            ready()
            assert evidence_path not in page.locator(".file-card[href]").evaluate_all("els=>els.map(a=>SarkariPeStudyRoutes.sourceFromURL(new URL(a.href)))")
            assert page.evaluate("p=>{const m=getResourceMeta(p);return m.slots===0&&m.type==='Research and evidence notes'&&isArchivalEvidenceDoc(p,m)&&!isLearnerHiddenDoc(p,{...m,slots:1})&&!isLearnerHiddenDoc(p,{...m,type:'Theory'})}",evidence_path)
            go({"doc":evidence_path})
            ready()
            assert page.evaluate("p=>SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document)===p",evidence_path)
            expect(page.locator("#content")).to_contain_text(phrase)
        go({"doc":"Chapters/Respiratory-System/Revision/"})
        ready()
        expect(page.locator(".file-card").first).to_be_visible()
        assert page.locator(".file-card").evaluate_all("(els)=>els.every(a=>SarkariPeStudyRoutes.sourceFromURL(new URL(a.href)).includes('/Revision/'))")
        fit()
        print(f"Section-specific index isolation passed at {width}x{height}.",flush=True)
        # Published unified PYQ folder and exact original legacy source route.
        anatomy_pyq="Chapters/Anatomy-and-Physiology/Previous-Year-Questions/"
        go({"doc":anatomy_pyq})
        ready()
        clean_pyq=page.locator("#unified-pyq")
        slots=int(clean_pyq.get_attribute("data-source-slots"))
        assert slots==int(clean_pyq.get_attribute("data-interactive"))+int(clean_pyq.get_attribute("data-source-cards"))
        summary=clean_pyq.locator(".unified-pyq-summary")
        interactive_count=clean_pyq.get_attribute("data-interactive")
        expect(summary).to_contain_text(interactive_count+" practice questions")
        assert "matching questions" not in summary.inner_text()
        expect(page.locator(".reader-progress-link")).to_have_count(0)
        toolbar=clean_pyq.locator(".collection-reader-toolbar")
        expect(toolbar.get_by_role("button",name="Focus mode")).to_be_visible()
        toolbar.get_by_role("button",name="Focus mode").click()
        expect(page.locator("#focus-study")).to_have_attribute("aria-pressed","true")
        toolbar.get_by_role("button",name="Exit focus").click()
        expect(page.locator("#focus-study")).to_have_attribute("aria-pressed","false")
        toolbar.get_by_role("button",name="Start timer").click()
        toolbar.get_by_role("button",name="Pause timer").click()
        expect(toolbar.get_by_role("button",name="Resume timer")).to_be_visible()
        expect(clean_pyq.locator(".unified-pyq-filters")).to_be_hidden()
        clean_pyq.get_by_role("button",name="Show question filters").click()
        clean_pyq.get_by_role("searchbox",name="Search previous year questions").fill("no matching pyq phrase xyz")
        expect(summary).to_contain_text("0 matching questions · "+interactive_count+" practice questions")
        pyq_folder="Chapters/Nursing-Foundations/Previous-Year-Questions/"
        pyq_chapter=next(c for c in expected["chapters"] if c["id"]=="Nursing-Foundations")
        pyq_records=[r for r in pyq_chapter["records"] if r["category"]=="pyq"]
        go({"doc":pyq_folder})
        ready()
        unified=page.locator("#unified-pyq")
        expect(unified).to_be_visible()
        expect(unified).to_have_attribute("data-source-slots",str(sum(r["slots"] for r in pyq_records)))
        expect(unified).to_have_attribute("data-interactive",str(sum(r["scoreable"] for r in pyq_records)))
        expect(unified.locator(".unified-pyq-filters")).to_be_hidden()
        unified.get_by_role("button",name="Show question filters").click()
        unified.get_by_role("searchbox",name="Search previous year questions").fill("Cheyne")
        expect(unified.locator('.unified-pyq-card[data-source-path$="03C-Respiration-Reported-Evidence.md"]')).to_have_count(0)
        expect(unified.locator('.unified-pyq-card:not([data-mode="interactive"])')).to_have_count(0)
        unified.locator(".unified-pyq-resources > summary").click()
        expect(unified.locator('.unified-pyq-resources a[href*="/03c-respiration-reported-evidence-"]')).to_be_visible()
        fit()
        go({"doc":pyq_folder+"01-Nursing-Process-Reported-Evidence.md"})
        ready()
        expect(page.locator(".unified-pyq-document-link")).to_be_visible()
        card=page.locator(".pyq-card").first
        expect(card.locator(".pyq-options li")).to_have_count(4)
        official_exam_source=card.locator(".pyq-exam-source a")
        expect(official_exam_source).to_be_visible()
        expect(official_exam_source).to_have_attribute("href","https://gmch.chdadmnrectt.in/pdf/qns-ans-booklet-2025.pdf")
        expect(page.locator(".pyq-card a[href*='testbook.com']")).to_have_count(0)
        explanation=card.locator(".pyq-explanation")
        expect(explanation).not_to_have_attribute("open","")
        explanation.locator("summary").first.click()
        expect(explanation).to_contain_text("Retrieved source")
        expect(explanation.locator(".video-link").first).to_be_visible()
        assert explanation.evaluate("""d=>[...d.querySelectorAll('.pyq-source-links a')].every(link=>[...d.querySelectorAll('a')].some(original=>!original.closest('.pyq-source-links')&&original.href===link.href))""")
        fit()
        go({"doc":"Chapters/Respiratory-System/MCQs/Day-01-Complete-Respiratory-Anatomy-Physiology.md"})
        ready()
        expect(page.locator("#content h1").first).to_have_text("Day 1 — Respiratory Anatomy & Physiology")
        expect(page.locator("#reader-title")).to_have_text("Day 1 — Respiratory Anatomy & Physiology")
        expect(page.locator(".practice-topic")).to_have_count(0)
        expect(page.locator(".practice-intro h2")).to_have_text("Interactive practice")
        expect(page.locator(".quiz-config input[type=checkbox]")).to_be_checked()
        expect(page.locator(".mobile-bank-context")).not_to_have_attribute("open","")
        expect(page.locator(".bank-supporting-references")).not_to_have_attribute("open","")
        expect(page.locator(".bank-practice-table tr[data-reference-kind=\"MCQ practice video\"]").first).to_be_attached()
        page.get_by_role("button",name="Learn with instant feedback").click()
        page.locator("input[name=learn-choice][value=B]").check()
        page.get_by_role("button",name="Check answer").click()
        expect(page.locator(".learn-feedback")).to_contain_text("Nice work")
        assert page.locator(".learn-feedback").evaluate("(e)=>getComputedStyle(e).animationName==='none'")
        expect(page.locator(".original-explanation")).to_be_visible()
        assert page.locator(".explanation-body").text_content().strip()==page.evaluate("""async()=>{const q=parseBank(await read(SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document))).items[0];const h=document.createElement('div');h.innerHTML=DOMPurify.sanitize(marked.parse(q.explanation,{gfm:true}),{ADD_TAGS:['details','summary'],FORBID_TAGS:['style','iframe','form'],FORBID_ATTR:['style','srcset']});return h.textContent.trim()}""")
        fit()
        assert page.evaluate("routineCount(loadRoutine())")==1
        page.goto(base+"?build="+commit+"&exam=nursing")
        expect(page.locator(".daily-progress-label strong")).to_have_text("1 / 50 MCQs",timeout=30000)
        expect(page.locator(".daily-action.primary-daily")).to_be_visible()
        expect(page.locator(".study-day.today strong")).to_have_text("1")
        go({"progress":"1","chapter":"Respiratory-System"})
        expand_folders(page,"progress","mcq")
        expect(page.locator(".completion-resource").filter(has_text="Day 1 — Respiratory Anatomy & Physiology").filter(has_text="1 / 44 checked").first).to_be_visible(timeout=30000)
        fit()
        # Return to the real bank: existing coverage persists, opening alone does not increase it.
        sample="Chapters/Respiratory-System/MCQs/Day-01-Complete-Respiratory-Anatomy-Physiology.md"
        go({"doc":sample})
        ready()
        expect(page.locator(".quiz-bank-progress small")).to_contain_text("1 / 44 checked")
        expect(page.locator(".quiz-bank-progress-line strong").last).to_have_text("2.3%")
        expect(page.locator(".quiz-bank-progress-line strong").first).to_have_text("In progress")
        page.get_by_role("button",name="Continue remaining 43 questions").click()
        expect(page.locator(".question-meta h3")).to_have_text("Question 1 / 43")
        for j in range(43):
            page.locator("input[name=learn-choice][value=B]").check()
            page.get_by_role("button",name="Check answer").click()
            if j<42:
                page.get_by_role("button",name="Next question").click()
        expect(page.locator(".quiz-bank-progress-line strong").last).to_have_text("100%")
        expect(page.locator(".quiz-bank-progress small")).to_contain_text("44 / 44 checked")
        expect(page.locator(".quiz-bank-progress")).to_have_class(__import__("re").compile("is-completed"))
        expect(page.locator(".quiz-bank-progress-line strong").first).to_have_text("Completed")
        page.get_by_role("button",name="Finish learning").click()
        page.get_by_role("button",name="Back to study material").click()
        expect(page.locator("#reader-completion input")).to_be_checked()
        page.reload()
        ready()
        expect(page.locator(".quiz-bank-progress-line strong").last).to_have_text("100%")
        go({"progress":"1","chapter":"Respiratory-System"})
        # Wait for asynchronous inventory and filter-handler initialization, not just DCL.
        expect(page.locator("#progress-list")).to_have_attribute("aria-busy","false",timeout=30000)
        expect(page.locator("#progress-filter-toggle")).to_be_enabled()
        page.locator("#progress-filter-toggle").click()
        page.locator("#progress-filter").select_option("done")
        expect(page.locator("#progress-filter")).to_have_value("done")
        expand_folders(page,"progress","mcq")
        expect(page.locator("#progress-filter")).to_have_value("done")
        expect(page.locator(".completion-resource")).to_have_count(1)
        expect(page.locator(".completion-resource .completion-question-label")).to_contain_text("44 / 44 checked")
        expect(page.locator(".completion-resource .completion-reset")).to_have_count(0)
        # Done-filtered rows leave the DOM synchronously after a real checkbox click.
        # Playwright uncheck() expects the same element to remain, so assert the
        # initial checked state, click, then verify both removal and saved state.
        done_checkbox=page.locator(".completion-resource input[type=checkbox]")
        expect(done_checkbox).to_be_checked()
        done_path=done_checkbox.get_attribute("data-progress-path")
        done_checkbox.click()
        expect(page.locator(".completion-resource")).to_have_count(0)
        assert page.evaluate("p=>!completionState(progressCatalog.find(r=>r.path===p),loadCompletion(),loadRoutine()).done",done_path),"Done toggle must persist as not completed"
        page.locator("#progress-filter").select_option("")
        expand_folders(page,"progress","mcq")
        page.once("dialog",lambda d:d.accept())
        page.locator(".completion-chapter-actions .completion-reset").click()
        go({"doc":sample})
        ready()
        expect(page.locator(".quiz-bank-progress-line strong").last).to_have_text("0%")
        expect(page.locator(".quiz-bank-progress-line strong").first).to_have_text("Not started")
        # Submitted timed answers count, but tentative selections do not.
        start_acknowledged_timed_test(page,page.get_by_role("button",name="Start timed practice"))
        expect(page.locator(".quiz-timer-ring")).to_be_visible()
        page.locator(".quiz-option input[value=B]").check()
        expect(page.locator(".quiz-bank-progress-line strong").last).to_have_text("0%")
        page.get_by_role("button",name="Submit test").click()
        page.get_by_role("button",name="Submit and see results").click()
        expect(page.locator(".quiz-bank-progress small")).to_contain_text("1 / 44 checked")
        assert page.evaluate("(p)=>Object.values(loadRoutine().outcomes[localDay()][p]).some(v=>v==='correct'||v==='incorrect')",sample)
        # All 44 were already checked today; a later partial submission must not erase earlier grades.
        assert page.evaluate("(p)=>Object.values(loadRoutine().outcomes[localDay()][p]).filter(v=>v==='skipped').length",sample)==0
        assert page.evaluate("()=>performanceStudyStats(loadRoutine()).daily.solved")==44
        # Independent empty browser storage verifies a genuine first-time partial timed submission.
        with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce") as fresh:
            probe=fresh.new_page()
            probe.goto(base+"?"+urlencode({"doc":sample,"build":commit}))
            expect(probe.locator("#status")).to_have_text(__import__("re").compile(r"^Live source"),timeout=30000)
            start_acknowledged_timed_test(probe,probe.get_by_role("button",name="Start timed practice"))
            expect(probe.locator(".quiz-timer-ring")).to_be_visible()
            probe.locator(".quiz-option input[value=B]").check()
            probe.get_by_role("button",name="Submit test").click()
            probe.get_by_role("button",name="Submit and see results").click()
            assert probe.evaluate("()=>performanceStudyStats(loadRoutine()).daily.solved")==1
            assert probe.evaluate("()=>performanceStudyStats(loadRoutine()).daily.unanswered")==43
            probe.goto(base+"?build="+commit+"&exam=nursing")
            expect(probe.locator(".performance-period[data-period=daily] strong")).to_have_text("1")
            expect(probe.locator(".performance-detail")).to_have_count(0)
            expect(probe.locator(".performance-period[data-period=daily] .period-wrong .period-badge-value")).to_have_text("0")
            expect(probe.locator(".performance-period[data-period=daily] .period-accuracy .period-badge-value")).to_have_text("100.0%")
            expect(probe.locator(".performance-period[data-period=daily] .period-correct .period-badge-value")).to_have_text("1 / 1")
            expect(probe.locator(".performance-period[data-period=daily] .period-skips .period-badge-sub")).to_have_text("97.7% skipped")
            assert probe.locator(".performance-period").evaluate_all("""cards=>{const labels=['Accuracy','Correct','Incorrect','Unanswered'];const rows=cards.map(c=>[...c.querySelectorAll('.period-badge')]);return cards.length===3&&rows.every(r=>r.map(x=>x.querySelector('.period-badge-label').textContent).join('|')===labels.join('|'))&&rows[0].every((x,i)=>rows.every(r=>Math.abs(r[i].getBoundingClientRect().top-x.getBoundingClientRect().top)<2&&Math.abs(r[i].getBoundingClientRect().height-x.getBoundingClientRect().height)<2&&getComputedStyle(r[i]).backgroundColor===getComputedStyle(x).backgroundColor))}""")
            expect(probe.locator(".performance-period[data-period=daily] .period-skips .period-badge-value")).to_have_text("43")
            expect(probe.locator(".daily-week-details")).to_have_attribute("open","")
            expect(probe.locator(".study-day.today .week-day-accuracy b")).to_have_text("100.0%")
            expect(probe.locator(".study-day.today .week-outcome[data-kind=unanswered] b")).to_have_text("43")
            assert probe.evaluate("document.documentElement.scrollWidth <= window.innerWidth+2")
        print(f"V12.7 published distinct daily answers, first-time skips and weighted accuracy passed at {width}x{height}.",flush=True)
        page.reload()
        expect(page.locator(".quiz-bank-progress small")).to_contain_text("1 / 44 checked",timeout=30000)
        # A wrong answer can be practised immediately, without waiting for the revision date.
        go({"doc":sample})
        ready()
        page.get_by_role("button",name="Learn with instant feedback").click()
        page.locator("input[name=learn-choice][value=A]").check()
        page.get_by_role("button",name="Check answer").click()
        page.once("dialog",lambda d:d.accept())
        page.get_by_role("button",name="Exit learning").click()
        page.get_by_role("button",name="Review mistakes (1)",exact=True).click()
        expect(page.locator(".question-meta h3")).to_have_text("Question 1 / 1")
        page.locator("input[name=learn-choice][value=B]").check()
        page.get_by_role("button",name="Check answer").click()
        page.get_by_role("button",name="Finish learning").click()
        expect(page.locator(".result-heading")).to_have_text("Mistake review complete!")
        page.get_by_role("button",name="Back to study material").click()
        expect(page.get_by_role("button",name="Review mistakes (1)",exact=True)).to_have_count(0)
        print("Immediate mistake review and removal after correct answer passed.",flush=True)
        # Real five-question practice: one correct, four wrong, then review the exact same set.
        page.get_by_role("button",name="Quick 5-question practice").click()
        chosen=page.evaluate("""async()=>{const p=SarkariPeStudyRoutes.sourceFromURL(new URL(location.href),document),b=parseBank(await read(p));return quickItems(loadRoutine(),p,b.items,'quick').map(q=>q.key)}""")
        for i,key in enumerate(chosen):
            answer=key if i==0 else next(x for x in "ABCD" if x!=key)
            page.locator(f"input[name=learn-choice][value={answer}]").check()
            page.get_by_role("button",name="Check answer").click()
            page.get_by_role("button",name="Finish learning" if i==4 else "Next question").click()
        expect(page.locator(".learning-result .result-score strong")).to_have_text("1 / 5")
        expect(page.locator(".learning-result .result-score")).to_contain_text("20.0% correct")
        expect(page.locator(".learning-greeting")).to_contain_text("needs more practice")
        expect(page.locator(".learning-result")).to_have_attribute("data-performance","review")
        expect(page.locator(".learning-result.result-celebration")).to_have_count(0)
        expect(page.locator(".learning-result .study-celebration,.learning-result .study-confetti")).to_have_count(0)
        expect(page.locator(".learning-result-stats")).to_contain_text("Incorrect")
        page.locator(".learning-missed-review > summary").click()
        expect(page.locator(".learning-missed-review .review-card")).to_have_count(4)
        expect(page.locator(".learning-missed-review .original-explanation")).to_have_count(4)
        page.get_by_role("button",name="Practise mistakes (4)",exact=True).click()
        expect(page.locator(".question-meta h3")).to_have_text("Question 1 / 4")
        for i,key in enumerate(chosen[1:]):
            page.locator(f"input[name=learn-choice][value={key}]").check()
            page.get_by_role("button",name="Check answer").click()
            page.get_by_role("button",name="Finish learning" if i==3 else "Next question").click()
        expect(page.locator(".learning-result .result-score strong")).to_have_text("4 / 4")
        expect(page.locator(".learning-result .result-score")).to_contain_text("100.0% correct")
        expect(page.locator(".learning-greeting")).to_have_text("Hurrah! Perfect score!")
        expect(page.locator(".learning-result.result-celebration")).to_be_visible()
        expect(page.locator(".learning-result > .study-celebration")).to_have_attribute("aria-hidden","true")
        expect(page.locator(".learning-result > .study-confetti")).to_have_count(0)
        assert page.locator(".learning-result .result-check").evaluate("(e)=>getComputedStyle(e).animationName==='none'")
        fit()
        print(f"Performance-based learning score, low-score coaching, exact missed-answer retry and perfect-score reward passed at {width}x{height}.",flush=True)
        # Daily total includes multiple banks and keeps increasing after 50.
        go({"doc":"Chapters/Nursing-Foundations/MCQs/01-Nursing-Process-and-Clinical-Judgment-20-MCQs.md"})
        ready()
        page.locator("#reader-completion input[type=checkbox]").check()
        page.goto(base+"?build="+commit+"&exam=nursing")
        expect(page.locator(".daily-target strong")).to_have_text("50 MCQs",timeout=30000)
        expect(page.locator(".daily-total strong")).to_have_text("64 MCQs")
        expect(page.locator(".daily-progress-label strong")).to_have_text("64 / 50 MCQs")
        expect(page.locator(".daily-progress-label")).to_contain_text("14 extra MCQs")
        expect(page.locator("#daily-study h2")).to_have_text("Hurrah! Goal exceeded!")
        expect(page.locator(".daily-congratulations .study-celebration")).to_be_visible()
        expect(page.locator(".daily-congratulations .study-confetti")).to_have_count(0)
        expect(page.locator(".daily-goal-status")).to_contain_text("128%")
        expect(page.locator(".study-day.today strong")).to_have_text("64")
        expect(page.locator(".daily-milestone[data-reached=true]")).to_have_count(4)
        fit()
        print(f"Fixed 50-MCQ goal, uncapped 64-question daily total, motivational milestones and mobile fit passed at {width}x{height}.",flush=True)
        # Page-wise polish: active navigation, filter reset, focus mode and reading preferences.
        go({"metrics":"1"})
        expect(page.locator("#metrics-link")).to_have_attribute("aria-current","page")
        expect(page.locator("#metrics-totals .metric-tile")).to_have_count(5,timeout=30000)
        verify_ambient_cards(page,"#metrics-totals .metric-tile",5)
        verify_mission_goal(page,expected)
        expect(page.locator(".metric-chapter")).to_have_count(0)
        expect(page.locator("#metrics-list")).to_have_count(0)
        expect(page.locator("#metrics-filter-panel")).to_be_hidden()
        page.locator("#metrics-filter-toggle").click()
        page.locator("#metrics-chapter").select_option("Respiratory-System")
        page.keyboard.press("Escape")
        expect(page.locator("#metrics-filter-panel")).to_be_hidden()
        expect(page.locator(".history-period")).to_have_count(3)
        assert page.locator(".history-periods").evaluate("e=>{const r=[...e.children].map(c=>c.getBoundingClientRect());return r.length===3&&Math.max(...r.map(x=>x.top))-Math.min(...r.map(x=>x.top))<2&&Math.max(...r.map(x=>x.width))-Math.min(...r.map(x=>x.width))<2}")
        # The shared context already completed one timed chapter answer. Its
        # durable answer event must contribute once, even when routine also
        # contains that same bank/question/day identity.
        assert page.evaluate("""p=>{const day=localDay(),rows=NursingStreak.readRecordedAnswers().filter(r=>r.day===day&&r.path===p),d=loadRoutine();return rows.length===1&&d.days[day]?.[p]?.filter(id=>id===rows[0].fingerprint).length===1}""",sample)
        shared_history_snapshot="()=>Object.fromEntries(Object.entries(localStorage).filter(([k])=>k===routineKey||k===completionKey||k.startsWith(NursingStreak.ANSWER_PREFIX)))"
        before_month_fixture=page.evaluate(shared_history_snapshot)
        # The monthly fixture expects only its synthetic history. A separate
        # context isolates the durable answer ledger as well as routine/marks.
        # Keep the same published Nursing Metrics entry, chapter and viewport.
        with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce") as history_context:
            history_context.route("https://raw.githubusercontent.com/**/*.md",lambda route:route.abort())
            history_page=history_context.new_page()
            history_page.goto(base+"?"+urlencode({"metrics":"1","chapter":"Respiratory-System","exam":"nursing","build":commit}),wait_until="domcontentloaded")
            expect(history_page.locator("#metrics-personal .history-period")).to_have_count(3,timeout=30000)
            expect(history_page.locator("#metrics-chapter")).to_have_value("Respiratory-System")
            assert history_page.evaluate("()=>localStorage.getItem(routineKey)===null&&NursingStreak.readRecordedAnswers().length===0&&Object.keys(currentStudyMarks()).length===0")
            verify_month_outcomes(history_page)
            assert history_page.evaluate("()=>localStorage.getItem(routineKey)===null&&NursingStreak.readRecordedAnswers().length===0&&Object.keys(currentStudyMarks()).length===0")
        assert page.evaluate(shared_history_snapshot)==before_month_fixture,"Monthly history fixture changed the existing learner context"
        print(f"V12.6 live alignment passed at {width}x{height}.",flush=True)
        print(f"V12.4 live Metrics filter and compact activity passed at {width}x{height}.",flush=True)
        fit()
        go({"progress":"1","chapter":"Respiratory-System"})
        expect(page.locator("#progress-link")).to_have_attribute("aria-current","page")
        filter_icon=page.locator("#progress-filter-toggle")
        expect(filter_icon).to_have_attribute("aria-expanded","false")
        expect(page.locator("#progress-filter-panel")).to_be_hidden()
        expect(page.locator("#progress-filter-panel>summary")).to_be_hidden()
        filter_min=overview_filter_target(page)
        assert filter_icon.bounding_box()["width"]>=filter_min
        assert filter_icon.bounding_box()["height"]>=filter_min
        filter_icon.click()
        expect(page.locator("#progress-chapter")).to_have_value("Respiratory-System")
        for panel_id,inside in (("#progress-summary-panel","#progress-summary"),("#progress-filter-panel","#progress-search")):
            panel=page.locator(panel_id)
            summary=page.locator("#progress-filter-toggle") if panel_id=="#progress-filter-panel" else panel.locator(":scope > summary")
            target_min=filter_min if panel_id=="#progress-filter-panel" else 44
            assert summary.bounding_box()["height"]>=target_min
            summary.click()
            expect(page.locator(inside)).to_be_hidden()
            summary.click()
            expect(page.locator(inside)).to_be_visible()
            fit()
        page.locator("#progress-search").fill("no matching topic xyz")
        expect(page.locator("#progress-list .empty-state")).to_be_visible()
        filter_icon.click()
        expect(page.locator("#progress-filter-panel")).to_be_hidden()
        expect(page.locator("#progress-list .empty-state")).to_be_visible()
        filter_icon.click()
        expect(page.locator("#progress-search")).to_have_value("no matching topic xyz")
        print(f"V12.1 live compact progress filter and preserved selections passed at {width}x{height}.",flush=True)
        page.locator("#clear-progress").click()
        expect(page.locator("#progress-search")).to_have_value("")
        expect(page.locator("#progress-chapter")).to_have_value("")
        go({"doc":sample})
        ready()
        expect(page.locator("#library-link")).to_have_attribute("aria-current","page")
        if width<=600:
            for i,panel_id in enumerate(("#reader-sections-panel","#reader-outline-panel","#reading-tools-panel")):
                icon=page.locator(f"#reader-panel-toggle-{i}")
                expect(icon).to_have_attribute("aria-expanded","false")
                expect(page.locator(panel_id)).to_be_hidden()
                assert icon.bounding_box()["height"]>=44
                icon.click()
                expect(page.locator(panel_id)).to_be_visible()
                icon.click()
                expect(page.locator(panel_id)).to_be_hidden()
            expect(page.locator(".practice-intro")).to_be_hidden()
            expect(page.locator(".mobile-bank-context")).not_to_have_attribute("open","")
            assert page.locator(".mobile-bank-context + h3").bounding_box()["y"]<height
            page.locator("#reader-panel-toggle-2").click()
        else:
            for panel_id,inside in (("#reader-sections-panel","#sections"),("#reading-tools-panel","#reading-size")):
                panel=page.locator(panel_id)
                summary=panel.locator(":scope > summary")
                assert summary.bounding_box()["height"]>=44
                summary.click()
                expect(page.locator(inside)).to_be_hidden()
                summary.click()
                expect(page.locator(inside)).to_be_visible()
        page.locator("#reading-size").select_option("large")
        expect(page.locator("body")).to_have_attribute("data-reading-size","large")
        page.locator("#focus-study").click()
        expect(page.locator("#reader-aside")).not_to_be_visible()
        expect(page.locator("#reader-sections-panel")).to_be_hidden()
        expect(page.locator("#focus-study")).to_have_attribute("aria-pressed","true")
        page.keyboard.press("Escape")
        expect(page.locator("#focus-study")).to_have_attribute("aria-pressed","false")
        if width>600:
            expect(page.locator("#reader-aside")).to_be_visible()
        else:
            expect(page.locator("#reader-panel-toggle-2")).to_be_visible()
        page.reload()
        ready()
        if width<=600:
            expect(page.locator("#reading-tools-panel")).to_be_hidden()
            page.locator("#reader-panel-toggle-2").click()
        expect(page.locator("#reading-size")).to_have_value("large")
        page.locator("#reading-size").select_option("normal")
        if width<=600:
            page.locator("#reader-panel-toggle-2").click()
            expect(page.locator(".study-mode-guide")).to_be_hidden()
        else:
            expect(page.locator(".study-mode-guide")).to_be_visible()
        fit()
        print(f"V11 home, library, chapter tabs, reader controls, practice, metrics and progress polish passed at {width}x{height}.",flush=True)
        # Cross-tab completion and saved question practice with real source.
        page.get_by_role("button",name="Quick 5-question practice").click()
        expect(page.locator(".question-meta h3")).to_have_text("Question 1 / 5")
        stem=page.locator(".question-stem").first.text_content()
        bookmark_stem=page.locator("button[data-bookmark-stem]").first.get_attribute("data-bookmark-stem")
        assert bookmark_stem
        page.locator("button[data-bookmark-stem]").first.click()
        expect(page.locator("button[data-bookmark-stem]").first).to_have_attribute("aria-pressed","true")
        other=ctx.new_page()
        other.goto(base+"?build="+commit+"#bookmarks")
        expect(other.locator("#marks .saved-practice-link").first).to_be_visible(timeout=30000)
        other.locator("#marks .saved-practice-link").first.click()
        expect(other.locator(".question-meta h3")).to_have_text("Question 1 / 1",timeout=30000)
        expect(other.locator(".question-stem").first).to_have_text(stem)
        assert other.locator(".question-stem").first.text_content()==stem
        assert other.locator(".question-stem").first.evaluate("""e=>!Array.from(e.textContent).some(c=>{const n=c.codePointAt(0);return n===0xfffd||(n>=0xd800&&n<=0xdfff)})""")
        expect(other.locator("button[data-bookmark-stem]").first).to_have_attribute("data-bookmark-stem",bookmark_stem)
        expect(other.get_by_role("button",name="Check answer")).to_be_disabled()
        other.locator("button[data-bookmark-stem]").first.click()
        expect(page.locator("button[data-bookmark-stem]").first).to_have_attribute("aria-pressed","false")
        other.close()
        go({"doc":sample})
        ready()
        second=ctx.new_page()
        second.goto(base+"?"+urlencode({"doc":sample,"build":commit}))
        expect(second.locator("#reader-completion input")).to_be_visible(timeout=30000)
        if second.locator("#reader-completion input").is_checked():
            second.locator("#reader-completion input").uncheck()
            expect(page.locator("#reader-completion input")).not_to_be_checked()
        second.locator("#reader-completion input").check()
        expect(page.locator("#reader-completion input")).to_be_checked()
        expect(page.locator(".quiz-bank-progress-line strong").last).to_have_text("100%")
        second.close()
        # Test genuine dark mode and reduced-motion CSS without changing study data.
        if THEME_PRESETS_EXPECTED:
            select_theme(page,theme_control(page,"#theme"),"midnight")
            expect(page.locator("html")).to_have_attribute("data-theme-preset","midnight")
        elif page.locator("html").get_attribute("data-theme")!="dark":
            page.locator("#theme").click()
        expect(page.locator("html")).to_have_attribute("data-theme","dark")
        fit()
        assert page.locator(".reader-head").evaluate("e=>getComputedStyle(e).animationName")== "none"
        # Exercise named anchors with a real browser DOM; actual historical source aliases remain covered by PR8 tests.
        assert page.evaluate("""()=>{const root=document.createElement('div'),p=document.createElement('p'),a=document.createElement('a'),h=document.createElement('h2');a.name='old heading';p.append(a);root.append(p,h);return studyFragmentTarget(root,'#old%20heading')===h&&studyFragmentTarget(root,'#%zz')===null}""")
        print(f"V11.1 cross-tab completion, saved-question practice, fragment resolver and dark reduced-motion UI passed at {width}x{height}.",flush=True)




        print(f"Automatic bank completion, cumulative coverage, remaining questions, reload, chapter tracker and reset passed at {width}x{height}.",flush=True)
        print(f"Published V8 UI {width}x{height}: chapter metrics, compact index, original source links, PYQ answers, reduced motion and responsive layout passed.",flush=True)
        # Held resources are absent from active chapter navigation and counts.
        go({"doc":"Chapters/Respiratory-System/README.md"})
        ready()
        expect(page.locator("#content")).not_to_contain_text("60 imported MCQs")
        expect(page.locator("#sections a[data-study-section=External-Practice-MCQs]")).to_have_count(0)
        expect(page.locator('a[href*="/medical-surgical-test-01-imported-60-"]')).to_have_count(0)
        fit()
        # The old external catalog aliases, imported bank, external test and
        # unfinished companion must fail closed with a visible neutral notice.
        held_routes=[p for p in publication_holds["paths"] if p not in publication_holds["draftPaths"] and p!=held_index]
        held_routes+=publication_holds["folderAliases"]+[p.rstrip("/") for p in publication_holds["folderAliases"]]
        held_routes+=publication_holds["draftPaths"][:1]+publication_holds["draftPaths"][-1:]
        for held_path in held_routes:
            verify_publication_hold_notice(page,held_path)
            fit()
        print(f"Published holds at {width}x{height}: neutral notices and active chapter return, no active quiz or external catalog.",flush=True)
        # Published-only study insights check, using isolated synthetic learner data.
        go({"doc":sample})
        ready()
        insights_fixture=page.evaluate("""async p=>{
          const items=parseBank(await read(p)).items,d=emptyRoutine(),day=localDay();
          const answers=Object.fromEntries(items.slice(0,5).map(q=>[q.id,[...'ABCD'].find(a=>a!==q.key)]));
          updateRoutine(d,p,items,answers,day);
          localStorage.setItem(routineKey,JSON.stringify(d));
          const attempt={signature:bankSignature(items),selected:{[items[0].id]:items[0].key},at:0,deadline:Date.now()+600000,penalty:0,finished:true};
          localStorage.setItem('nursing-attempt-v1:'+p,JSON.stringify(attempt));
          return difficultyCounts(items);
        }""",sample)
        page.reload()
        ready()
        level=page.get_by_role("combobox",name="Learning difficulty")
        expect(level).to_be_visible()
        expect(level.locator("option[value=easy]")).to_have_text(f"Easy ({insights_fixture['easy']})")
        level.select_option("easy")
        page.get_by_role("button",name="Learn with instant feedback").click()
        expect(page.locator(".question-meta h3")).to_have_text(f"Question 1 / {insights_fixture['easy']}")
        expect(page.locator(".question-meta .difficulty-label[data-level=easy]")).to_be_visible()
        page.get_by_role("button",name="Exit learning").click()
        page.goto(base+"?build="+commit+"&exam=nursing")
        for theme in ("light","dark"):
            if THEME_PRESETS_EXPECTED:
                preset="midnight" if theme=="dark" else "sky"
                select_theme(page,theme_control(page,"#theme"),preset)
                page.reload(wait_until="domcontentloaded")
                expect_theme_preference(page,"#theme",preset)
                expect(page.locator("html")).to_have_attribute("data-theme-preset",preset)
            else:
                page.evaluate("(t)=>localStorage.setItem('nursing-theme',t)",theme)
                page.reload(wait_until="domcontentloaded")
            expect(page.locator("html")).to_have_attribute("data-theme",theme)
            for panel in (page.locator("#weak-topics-panel"), page.locator("#test-history-panel")):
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
            fit()
            print(f"Compact study insights {theme} {width}x{height}: collapsed defaults, count, color, size and reversible disclosure passed.",flush=True)
        expect(page.locator("#weak-topics-panel")).to_contain_text("0 / 5 correct",timeout=30000)
        expect(page.locator("#test-history-panel")).to_contain_text("Date not recorded")
        expect(page.locator("#test-history-panel")).to_contain_text("Duration unavailable")
        expect(page.locator("#test-history-panel")).to_contain_text("Score 1.00 / 44")
        fit()
        page.locator("#weak-topics-panel").get_by_role("link",name="Practise this topic").click()
        expect(page.locator(".question-meta h3")).to_have_text("Question 1 / 5",timeout=30000)
        fit()
        print(f"Published weak-topic practice, difficulty filter and recovered score history passed at {width}x{height}.",flush=True)
        ctx.close()
    browser.close()
