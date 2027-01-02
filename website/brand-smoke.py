"""Verify JustMockAI presentation across generated pages and learner routes.

No live learner data, storage migration, domain change, or external connection.
"""
import os
import json
import re
from pathlib import Path
from html.parser import HTMLParser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright, expect

SITE = Path(__file__).resolve().parent
RAILWAY_MANIFEST = json.loads((SITE/"railway-manifest.json").read_bytes())
PUBLIC_FILES = [
    "index.html", "exams.html", "master-series.html", "study-directory.html", "nursing/index.html",
    "study-backup.html", "weekly-competition.html", "about.html",
    "editorial.html", "privacy.html", "terms.html", "contact.html", "disclaimer.html", "norcet/mock-tests/index.html",
]
PUBLIC_FILES += [p.relative_to(SITE).as_posix() for p in (SITE/"nursing").glob("*/index.html")]
PUBLIC_FILES += [p.relative_to(SITE).as_posix() for p in (SITE/"ssc").rglob("index.html")]
assert len(PUBLIC_FILES) >= 60, PUBLIC_FILES

class DisplayAudit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []
        self.skip = False
        self.attrs = []
    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.skip = True
        for key, val in attrs:
            if key in {"title", "alt", "aria-label", "content"} and val:
                self.attrs.append(val)
    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.skip = False
    def handle_data(self, data):
        if not self.skip:
            self.text.append(data)

for filename in PUBLIC_FILES + ["../deployment/cloudflare/404.html"]:
    original = (SITE / filename).read_text(encoding="utf-8")
    audit=DisplayAudit()
    audit.feed(original)
    display=" ".join(audit.text+audit.attrs).replace("sarkaripe.pages.dev", "")  # actual hosting origin remains unchanged
    assert not re.search(r"\bSarkari\s*Pe\b|\bGovt?Prep\b",display,re.I), filename
    assert "JustMockAI" in display, filename
    assert 'JustMock<span class="brand-accent">AI</span>' in original, filename
    assert 'brand.css?v=2-violet-justmockai' in original and 'favicon.svg?v=3-justmockai' in original, filename

# Verify the social card is a real 1200x630 PNG, not a stale or relabelled SVG.
import struct
png=(SITE/"seo-share.png").read_bytes()
assert png[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II",png[16:24])==(1200,630)
assert "#6d28d9" in (SITE/"brand.css").read_text() and "#c4b5fd" in (SITE/"brand.css").read_text()
assert "JustMockAI" in (SITE/"favicon.svg").read_text()

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(QuietHandler,directory=str(SITE)))
Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}/"
 
def check_brand(page, selector):
    mark=page.locator(selector).first
    expect(mark).to_be_visible(timeout=30000)
    accent=mark.locator(".brand-accent")
    expect(accent).to_have_text("AI")
    if mark.locator("img").count():
        page.wait_for_function("e=>e.complete&&e.naturalWidth>0",arg=mark.locator("img").element_handle())
    assert "JustMockAI" in re.sub(r"\s+", "", mark.inner_text()), page.url
    box=mark.evaluate("""e=>{
      const r=e.getBoundingClientRect(),a=e.querySelector('.brand-accent'),s=getComputedStyle(a),p=a.getBoundingClientRect();
      const probe=document.createElement('span');probe.style.color='var(--justmock-brand-accent)';e.append(probe);
      const expected=getComputedStyle(probe).color;probe.remove();
      const img=e.querySelector('img'); 
      let contrast=null;
      {
        let surface=e;while(surface&&getComputedStyle(surface).backgroundColor==='rgba(0, 0, 0, 0)')surface=surface.parentElement;
        const canvas=document.createElement('span');canvas.style.backgroundColor='Canvas';canvas.style.color='CanvasText';e.append(canvas);
        const bg=surface?getComputedStyle(surface).backgroundColor:getComputedStyle(canvas).backgroundColor;
        const color=getComputedStyle(e).color;canvas.remove();
        const luminance=c=>{const rgb=c.match(/[0-9.]+/g).slice(0,3).map(x=>Number(x)/255).map(x=>x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4));return .2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2]};
        const ratio=(f,b)=>(Math.max(luminance(f),luminance(b))+.05)/(Math.min(luminance(f),luminance(b))+.05);
        contrast=ratio(s.color,bg);
        if(e.classList.contains('utility-brand'))contrast=Math.min(contrast,ratio(color,bg));
      }
      const overlap=e.matches('header .brand')?[...e.parentElement.children].filter(x=>x!==e&&x.getBoundingClientRect().width>0&&x.getBoundingClientRect().height>0&&getComputedStyle(x).visibility!=='hidden'&&getComputedStyle(x).display!=='none').filter(x=>{
        const b=x.getBoundingClientRect(),ix=Math.min(b.right,r.right)-Math.max(b.left,r.left),iy=Math.min(b.bottom,r.bottom)-Math.max(b.top,r.top);
        return ix>1&&iy>1;
      }).map(x=>x.className):[];
      return {contrast,overlap,fit:r.left>=-2&&r.right<=innerWidth+2&&p.right<=r.right+1,
        accent:s.color,expected,spacing:parseFloat(s.marginInlineStart),allFit:document.documentElement.scrollWidth<=innerWidth+2,
        icon:!img||(img.complete&&img.naturalWidth>0&&img.src.includes('favicon.svg?v=3-justmockai'))};
    }""")
    assert not box["overlap"] and box["fit"] and box["allFit"] and box["icon"] and box["spacing"]>0 and box["accent"]==box["expected"], (page.url,box)
    assert "JustMockAI" in page.title(), (page.url,page.title())
    if box["contrast"] is not None:
        assert box["contrast"] >= 4.5, (page.url,box)

try:
    with sync_playwright() as p:
        launch={}
        if os.environ.get("JUSTMOCK_TEST_CHROMIUM"):
            launch["executable_path"]=os.environ["JUSTMOCK_TEST_CHROMIUM"]
        browser=p.chromium.launch(**launch)
        for width,height in [(1440,900),(390,844),(320,720)]:
            with browser.new_context(viewport={"width":width,"height":height},is_mobile=width<600,has_touch=width<600,reduced_motion="reduce",service_workers="block") as ctx:
                ctx.route("**/*",lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
                page=ctx.new_page()
                # Seed legacy preference by its original key, and verify that the
                # new visual identity continues to use it. Other keys are covered
                # exhaustively by the existing backup and study regression suites.
                page.goto(base+"exams.html?exam=all",wait_until="domcontentloaded")
                for url in ("exams.html?exam=all","?exam=nursing","exams.html?exam=ssc&library=1","master-series.html"):
                    page.goto(base+url,wait_until="domcontentloaded")
                    expect(page.locator("header .brand").first).to_be_visible(timeout=30000)
                    for preset in ("system","sky","mint","sand","midnight","forest","ember"):
                        page.evaluate("t=>SarkariPeThemes.set(t)",preset)
                        check_brand(page,"header .brand")
                        check_brand(page,"footer .footer-wordmark")
                        if url=="master-series.html":
                            assert page.locator(".master-topbar .brand").evaluate("e=>getComputedStyle(e).fontWeight")=="750"
                        assert page.evaluate("localStorage.getItem('sarkaripe-theme-preset-v1')") == preset
                page.goto(base+"about.html",wait_until="load")
                about=page.locator(".policy-article").inner_text()
                assert about.index("Our SSC workspace") < about.index("Our Nursing workspace")
                assert "Our Railway workspace offers published RRB Group D" in about
                assert "Railway recruitment preparation, beginning with RRB Group D, is being prepared" not in about
                page.goto(base+"exams.html?exam=all",wait_until="domcontentloaded")
                expect(page.locator(".exam-chooser-grid .exam-family-count")).to_have_count(3,timeout=30000)
                guide=page.locator("#all-exam-preparation-guide")
                expect(guide).to_be_visible(timeout=30000)
                assert guide.locator("a[href$='/mock-tests/']").count()==0
                for heading in ("SSC preparation", "NORCET and Staff Nurse preparation", "Railway Group D preparation", "Review your results"):
                    expect(guide.get_by_role("heading", name=heading, exact=True)).to_be_visible()
                expect(guide.get_by_role("link", name="editorial policy", exact=True)).to_be_visible()
                expect(page.get_by_role("link",name="My Progress").first).to_be_visible()
                assert guide.evaluate("e=>{const b=e.getBoundingClientRect();return b.left>=0&&b.right<=innerWidth+1}"), (page.url,width)
                assert page.locator(".exam-chooser-grid .exam-family-count").evaluate_all("nodes=>nodes.map(n=>n.dataset.family)")==["ssc","railway","nursing"]
                expect(page.locator(".exam-family-count[data-family=railway]")).to_have_text(f"{RAILWAY_MANIFEST['questionCount']:,} questions")
                for url,selector in [("about.html",".policy-brand"),("study-directory.html",".policy-brand"),("nursing/index.html",".brand"),("ssc/index.html",".brand"),("nursing/nursing-foundations/index.html",".brand"),("contact.html",".policy-brand"),("disclaimer.html",".policy-brand"),("study-backup.html",".utility-brand"),("weekly-competition.html",".utility-brand")]:
                    page.goto(base+url,wait_until="load")
                    check_brand(page,selector)
                for mode in ("light","dark"):
                    page.evaluate("t=>localStorage.setItem('nursing-theme',t)",mode)
                    for policy in ("about.html","contact.html","study-directory.html"):
                        page.goto(base+policy,wait_until="load")
                        assert page.evaluate("document.documentElement.dataset.theme")==mode
                        check_brand(page,".policy-brand")
                        nav=page.locator(".policy-header .policy-navlink")
                        assert page.locator(".policy-header > div").evaluate("e=>getComputedStyle(e).flexWrap")=="wrap"
                        assert nav.evaluate("e=>{const b=e.getBoundingClientRect();return b.height>=44&&b.left>=0&&b.right<=innerWidth+1&&e.scrollWidth<=e.clientWidth+1}"), (page.url,width,mode)
                        page.locator(".policy-header .policy-brand").press("Tab")
                        expect(nav).to_be_focused()
                        assert nav.evaluate("e=>e.matches(':focus-visible')&&getComputedStyle(e).outlineStyle==='solid'&&parseFloat(getComputedStyle(e).outlineWidth)>=2"), (page.url,width,mode)
                        footer_link=page.locator(".policy-footer a").first
                        footer_link.focus()
                        assert footer_link.evaluate("e=>e.matches(':focus-visible')&&getComputedStyle(e).outlineStyle==='solid'&&parseFloat(getComputedStyle(e).outlineWidth)>=2"), (page.url,width,mode)
                    page.goto(base+"study-backup.html",wait_until="load")
                    check_brand(page,".utility-brand")
                    page.emulate_media(color_scheme=mode)
                    page.goto(base+"weekly-competition.html",wait_until="load")
                    check_brand(page,".utility-brand")
                print(f"JustMockAI brand passed at {width}px across six themes and public pages.")
        browser.close()
finally:
    server.shutdown()
