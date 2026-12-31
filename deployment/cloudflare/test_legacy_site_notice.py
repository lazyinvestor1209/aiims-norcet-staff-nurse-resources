"""Offline exact legacy-host notice tests; network intercepted in Chromium."""
import mimetypes
import tempfile
import unittest
from urllib.parse import unquote, urlsplit
from pathlib import Path
from legacy_site_notice import apply_legacy_notice, SCRIPT, TOP_LEVEL, NATIVE

FIXTURE = '<!doctype html><html><head><title>Fixture</title></head><body><main>Practice</main></body></html>'


class LegacyNoticeTest(unittest.TestCase):
    def test_package_scope_and_repeat(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            selected = ("index.html", "exams.html", "study-backup.html", "404.html",
                        "ssc/chapters/ga-history/index.html",
                        "nursing/index.html", "nursing/nursing-foundations/index.html",
                        "nursing/nursing-foundations/study/mcqs/bank-0123456789abcdef/index.html",
                        "norcet/mock-tests/mock-004/index.html")
            excluded = ("source-cache/Chapters/source.html", "private/index.html", "nursing/unknown/extra.html")
            for name in selected+excluded:
                path = root/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(FIXTURE,encoding="utf-8")
            self.assertEqual(apply_legacy_notice(root),len(selected))
            self.assertEqual(apply_legacy_notice(root),len(selected))
            for name in selected:
                html=(root/name).read_text(encoding="utf-8")
                self.assertEqual(html.count(SCRIPT),1)
                self.assertEqual(html.replace(SCRIPT+"\n",""),FIXTURE)
            for name in excluded:
                self.assertEqual((root/name).read_text(encoding="utf-8"),FIXTURE)

    def test_packaged_actual_targets(self):
        root=Path(__file__).resolve().parent/"public"
        if not root.exists():
            self.skipTest("actual finalized candidate not built yet")
        selected=[]
        for file in root.rglob("*.html"):
            relative=file.relative_to(root).as_posix()
            if relative in TOP_LEVEL or NATIVE.fullmatch(relative):
                selected.append(relative)
                self.assertEqual(file.read_text(encoding="utf-8").count(SCRIPT),1,relative)
            else:
                self.assertNotIn('id="legacy-site-move-script"',file.read_text(encoding="utf-8"),relative)
        self.assertIn("index.html",selected)
        self.assertIn("norcet/mock-tests/index.html",selected)
        self.assertIn("nursing/index.html",selected)

    def test_host_scope_links_and_active_focus(self):
        from playwright.sync_api import sync_playwright
        html=FIXTURE.replace("</head>",SCRIPT+"</head>")
        with sync_playwright() as engine:
            browser=engine.chromium.launch()
            for width in (320,1440):
                context=browser.new_context(viewport={"width":width,"height":900})
                context.route("**/*",lambda route:route.fulfill(status=200,content_type="text/html",body=html))
                page=context.new_page()
                # Exact legacy HTTPS only; no provider traffic and no private data.
                for host in ("https://www.justmockai.com","https://justmockai.com",
                             "https://preview.sarkaripe.pages.dev","https://sarkaripe.pages.dev.example.test"):
                    page.goto(host+"/?session=synthetic#private")
                    self.assertEqual(page.locator("#legacy-site-move").count(),0)
                old="https://sarkaripe.pages.dev/norcet/mock-tests/mock-004/?attempt=synthetic#private"
                page.add_init_script("Date.now=()=>Date.parse('2027-01-01T00:00:00+05:30')")
                page.goto(old)
                banner=page.locator("#legacy-site-move")
                self.assertTrue(banner.is_visible())
                self.assertIn("20 January 2027",banner.inner_text())
                self.assertIn("will close",banner.inner_text())
                self.assertEqual(page.url,old)
                link=banner.get_by_role("link",name="www.justmockai.com")
                self.assertEqual(link.get_attribute("href"),"https://www.justmockai.com/")
                self.assertEqual(link.get_attribute("referrerpolicy"),"no-referrer")
                self.assertEqual(banner.get_by_role("link",name="Back up study progress").get_attribute("href"),"https://sarkaripe.pages.dev/study-backup.html")
                self.assertEqual(page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),True)
                self.assertGreaterEqual(link.bounding_box()["height"],44 if width==320 else 32)
                page.evaluate("document.body.dataset.mockSession='active'")
                self.assertFalse(banner.is_visible())
                page.evaluate("delete document.body.dataset.mockSession")
                self.assertTrue(banner.is_visible())
                page.evaluate("document.body.dataset.masterScreen='exam'")
                self.assertFalse(banner.is_visible())
                page.evaluate("delete document.body.dataset.masterScreen")
                self.assertTrue(banner.is_visible())
                context.close()
            after=browser.new_context();after.route('**/*',lambda route:route.fulfill(status=200,content_type='text/html',body=html))
            late=after.new_page();late.add_init_script("Date.now=()=>Date.parse('2027-01-20T00:00:00+05:30')")
            late.goto('https://sarkaripe.pages.dev/')
            self.assertIn('planned move date was 20 January 2027',late.locator('#legacy-site-move').inner_text())
            self.assertEqual(late.url,'https://sarkaripe.pages.dev/')
            after.close();browser.close()

    def test_actual_packaged_studio_masthead_and_nav_geometry(self):
        root=(Path(__file__).resolve().parent/"public").resolve()
        if not root.exists():
            self.skipTest("actual finalized candidate not built yet")
        from playwright.sync_api import sync_playwright
        def serve(route):
            url=urlsplit(route.request.url)
            if url.scheme!="https" or url.netloc not in {"sarkaripe.pages.dev","www.justmockai.com"}:
                return route.abort()
            relative=unquote(url.path).lstrip("/")
            target=(root/relative).resolve()
            if not target.is_relative_to(root):
                return route.abort()
            if target.is_dir():
                target=target/"index.html"
            elif not target.is_file() and not target.suffix:
                target=target.with_suffix(".html")
            if not target.is_file():
                return route.fulfill(status=404,body="Not found")
            mime=mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            return route.fulfill(status=200,content_type=mime,body=target.read_bytes())
        with sync_playwright() as engine:
            browser=engine.chromium.launch()
            for width in (320,1440):
                context=browser.new_context(viewport={"width":width,"height":900})
                context.route("**/*",serve)
                page=context.new_page()
                # Current real public artifact with the real shared root assets.
                # The legacy host is intercepted; no provider calls or learner data.
                page.goto("https://sarkaripe.pages.dev/?exam=nursing&library=1",wait_until="domcontentloaded")
                page.locator("#legacy-site-move").wait_for(state="visible",timeout=30000)
                nav=page.locator("header.topbar .studio-nav > a").first
                nav.wait_for(state="visible",timeout=30000)
                page.wait_for_function("!document.querySelector('#workspace-startup')",timeout=30000)
                header=page.locator("body > header.topbar")
                notice=page.locator("#legacy-site-move")
                assert page.evaluate("document.querySelector('body > header.topbar').nextElementSibling.id==='legacy-site-move'")
                h,b,n=header.bounding_box(),notice.bounding_box(),nav.bounding_box()
                self.assertTrue(h and b and n)
                self.assertGreaterEqual(b["y"]+1,h["y"]+h["height"])
                if width>=1000:
                    self.assertGreaterEqual(n["y"]+1,h["y"]+h["height"])
                    rail=page.locator("header.topbar .studio-nav").bounding_box()
                    self.assertGreaterEqual(b["x"]+1,rail["x"]+rail["width"])
                self.assertTrue(nav.evaluate("a=>{const r=a.getBoundingClientRect();const x=r.left+r.width/2,y=r.top+r.height/2;const hit=document.elementFromPoint(x,y);return !!hit&&(a===hit||a.contains(hit))}"))
                self.assertEqual(page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),True)
                page.goto("https://sarkaripe.pages.dev/nursing/",wait_until="domcontentloaded")
                page.locator("#legacy-site-move").wait_for(state="visible",timeout=30000)
                page.locator("#count",has_text="36 of 36 chapters").wait_for(state="visible",timeout=30000)
                self.assertEqual(page.url,"https://sarkaripe.pages.dev/nursing/")
                self.assertTrue(page.locator("#library").is_visible())
                self.assertEqual(page.locator("#legacy-site-move").get_by_role("link",name="Back up study progress").get_attribute("href"),"https://sarkaripe.pages.dev/study-backup.html")
                before="https://sarkaripe.pages.dev/study-directory.html"
                page.goto(before,wait_until="domcontentloaded")
                page.locator("#count",has_text="36 of 36 chapters").wait_for(state="visible",timeout=30000)
                self.assertEqual(page.url,before)
                self.assertTrue(page.locator("#legacy-site-move").is_visible())
                self.assertEqual(page.locator("#legacy-site-move").get_by_role("link",name="Back up study progress").get_attribute("href"),"https://sarkaripe.pages.dev/study-backup.html")
                self.assertEqual(page.locator("link[rel=canonical]").get_attribute("href"),"https://www.justmockai.com/nursing/")
                self.assertEqual(page.locator("meta[name=robots]").get_attribute("content"),"noindex, follow")
                page.goto("https://www.justmockai.com/study-directory.html?q=Respiratory&attempt=synthetic#private",wait_until="domcontentloaded")
                page.wait_for_url("https://www.justmockai.com/nursing/?q=Respiratory",timeout=30000)
                page.locator("#count",has_text="1 of 36 chapters").wait_for(state="visible",timeout=30000)
                self.assertEqual(page.locator("#legacy-site-move").count(),0)
                self.assertEqual(page.locator("link[rel=canonical]").get_attribute("href"),"https://www.justmockai.com/nursing/")
                page.goto("https://www.justmockai.com/study-directory",wait_until="domcontentloaded")
                page.wait_for_url("https://www.justmockai.com/nursing/",timeout=30000)
                page.locator("#count",has_text="36 of 36 chapters").wait_for(state="visible",timeout=30000)
                self.assertEqual(page.locator("#legacy-site-move").count(),0)
                context.close()
            browser.close()


if __name__=="__main__":
    unittest.main()
