"""Small offline packaging test; the PR workflow also builds the complete checkout."""
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from build import package, REQUIRED
from build_sarkaripe import add_search_console_verification, SEARCH_CONSOLE_TAG, brand, HTML_FILES
from seo import add_seo_metadata, Head, ORIGIN, schema_for
from public_index_policy import (PRIMARY_ORIGIN, PUBLIC_ORIGINS, RAILWAY_PUBLIC_ROUTES, public_rule,
                                 verify_header_config, validate_public_index_policy)
from trust import add_trust_footer, NOTICE, LINK, apply_trust_footers
from library_alias import apply_library_alias, SCRIPT as LIBRARY_ALIAS_SCRIPT
import re
import subprocess
import importlib.util
import hashlib
from xml.etree import ElementTree as ET
from html import unescape


class PackagingTest(unittest.TestCase):
    def test_public_credential_audit_blocks_without_logging_value(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from public_presentation import audit_public
        with tempfile.TemporaryDirectory() as temp:
            site = Path(temp)
            (site / "index.html").write_text("<h1>Safe public page</h1>")
            log = StringIO()
            with redirect_stdout(log):
                self.assertEqual(audit_public(site), 0)
            synthetic = "gh" + "p_" + "x" * 36
            (site / "sample.js").write_text(synthetic)
            with redirect_stdout(log), self.assertRaises(RuntimeError):
                audit_public(site)
            self.assertNotIn(synthetic, log.getvalue())


    def test_public_snapshot_and_missing_source(self):
        with tempfile.TemporaryDirectory() as temp:
            site = Path(temp) / "website"
            output = Path(temp) / "out"
            output.mkdir()
            for name in REQUIRED:
                p = site / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(json.dumps({"sourceCommit": "candidate"}) if
                             p.suffix == ".json" else "exact source", encoding="utf-8")
            (site / "study-home-metrics.json").write_text(json.dumps({"sourceCommit": "candidate", "homeSummary": True}),encoding="utf-8")
            (site / "quiz.js").write_text("runtime")
            (site / "quiz.test.cjs").write_text("test code")
            (site / "build-site-data.py").write_text("build code")
            (site / ".env").write_text("not public")
            p = site / "exams" / "ssc" / "src" / "app.js"
            p.parent.mkdir(parents=True)
            p.write_text("SSC runtime")
            landing=site / "nursing" / "nursing-foundations" / "index.html"
            landing.parent.mkdir(parents=True)
            landing.write_text("<h1>Nursing Foundations</h1>", encoding="utf-8")
            (site / "nursing" / ".generated-chapter-landings").write_text("internal marker")
            ssc_landing = site / "ssc" / "chapters" / "quant-arithmetic" / "index.html"
            ssc_landing.parent.mkdir(parents=True)
            ssc_landing.write_text("<h1>Arithmetic</h1>", encoding="utf-8")
            (site / "ssc" / ".generated-ssc-landings").write_text("internal marker")
            count, size = package(site, output, "candidate")
            self.assertEqual(count, len(REQUIRED) + 6)
            self.assertGreater(size, 0)
            for name in REQUIRED:
                self.assertEqual((site / name).read_bytes(), (output / name).read_bytes())
            self.assertTrue((output / "404.html").exists())
            self.assertTrue((output / "_headers").exists())
            headers = (output / "_headers").read_text(encoding="utf-8")
            self.assertTrue(headers.startswith("/*\n"))
            self.assertIn("  X-Robots-Tag: noindex\n", headers)
            self.assertIn("frame-ancestors 'none'; object-src 'none'; base-uri 'self'", headers)
            self.assertIn("X-Frame-Options: DENY", headers)
            self.assertIn("camera=(self), fullscreen=(self), microphone=(), geolocation=()", headers)
            self.assertIn("/study-home-metrics.json\n  Cache-Control: no-cache", headers)
            self.assertIn("/nursing-canonical-cache/*\n  Cache-Control: no-cache", headers)
            self.assertNotIn("/nursing-canonical-cache/*\n  ! X-Robots-Tag", headers)
            missing = (output / "404.html").read_text(encoding="utf-8")
            self.assertIn('name="robots" content="noindex, follow"', missing)
            for route in ('/exams?exam=all', '/exams?exam=ssc', '/?exam=nursing', '/contact'):
                self.assertIn('href="' + route + '"', missing)
            self.assertIn(NOTICE, missing)

            public = ("", "exams", "about", "editorial", "privacy", "terms", "contact", "disclaimer",
                      "nursing/", "norcet/mock-tests/", "robots.txt", "sitemap.xml")
            chapter_ids = ["anatomy-and-physiology","biochemistry-and-pathology","cardiovascular-system","child-health-nursing","communicable-and-tropical-diseases","community-health-nursing","emergency-and-critical-care-nursing","endocrine-system","eye-and-ent-nursing","fluids-electrolytes-and-acid-base","gastrointestinal-system","general-knowledge-and-aptitude","geriatric-nursing","gynecological-and-reproductive-nursing","hematology-and-blood-disorders","hepatobiliary-and-pancreatic-system","immunology-allergy-and-rheumatology","infection-control-and-microbiology","integumentary-system-and-burns","mental-health-nursing","musculoskeletal-system","neonatal-nursing","nervous-system","neurological-system","nursing-foundations","nursing-management-and-education","nursing-research-and-statistics","nutrition-and-dietetics","obstetric-and-midwifery-nursing","oncology-and-palliative-care","perioperative-nursing","pharmacology","professional-ethics-law-and-informatics","psychology-and-sociology","renal-and-urinary-system","respiratory-system"]
            public += tuple("nursing/" + chapter + "/" for chapter in chapter_ids)
            root = Path(__file__).resolve().parents[2]
            guides = json.loads((root/"deployment/ssc/chapter-landing-guides.json").read_text())["chapters"]
            public += ("ssc/", "ssc/mock-tests/") + tuple("ssc/chapters/" + chapter + "/" for chapter in guides)
            self.assertTrue((output / "nursing/nursing-foundations/index.html").is_file())
            self.assertFalse((output / "nursing/.generated-chapter-landings").exists())
            self.assertTrue((output / "ssc/chapters/quant-arithmetic/index.html").is_file())
            self.assertFalse((output / "ssc/.generated-ssc-landings").exists())
            verify_header_config(headers)
            self.assertEqual(PRIMARY_ORIGIN, ORIGIN)
            for host in PUBLIC_ORIGINS:
                for path in public:
                    rule = public_rule(host + "/" + path)
                    self.assertIsNotNone(rule, (host, path))
                    self.assertIn(rule + "\n  ! X-Robots-Tag\n", headers)
                for private in ("source-cache/Chapters/example.md", "study-backup.html", "study-directory", "study-directory.html",
                                "master-series", "ssc-data/v2/manifest.json",
                                "_static/" + "a" * 64 + "/studio.css",
                                "nursing/hidden/nested/", "ssc/chapters/hidden/private/",
                                "nursing/hidden/file.html", "unrecognized-path"):
                    self.assertIsNone(public_rule(host + "/" + private), (host, private))
                self.assertNotIn(host + "/*\n  ! X-Robots-Tag", headers)
                self.assertNotIn(host + "/nursing/*\n  ! X-Robots-Tag", headers)
                self.assertNotIn(host + "/ssc/*\n  ! X-Robots-Tag", headers)
                self.assertIn(host + "/source-cache/*\n  X-Robots-Tag: noindex", headers)
            for host in ("https://hash.sarkaripe.pages.dev", "https://branch.sarkaripe.pages.dev",
                         "https://unknown.justmockai.com", "https://other.example"):
                for path in public:
                    self.assertIsNone(public_rule(host + "/" + path), (host, path))
            for route in RAILWAY_PUBLIC_ROUTES:
                self.assertEqual(public_rule(PRIMARY_ORIGIN + route), PRIMARY_ORIGIN + route)
                self.assertIn(PRIMARY_ORIGIN + route + "\n  ! X-Robots-Tag\n", headers)
                for host in (*PUBLIC_ORIGINS[1:], "https://branch.sarkaripe.pages.dev"):
                    self.assertIsNone(public_rule(host + route))
            for route in ("/railway/mock-tests/saved/", "/railway/mock-tests/rrb-level1-cen09-2025-cbt-mock-01/",
                          "/railway/mock-tests/rrb-level1-cen09-2025-cbt-mock-01/result/", "/railway-catalog.json", "/railway-manifest.json"):
                self.assertIsNone(public_rule(PRIMARY_ORIGIN + route))
            self.assertTrue((output / "exams/ssc/src/app.js").exists())
            for name in ("quiz.test.cjs", "build-site-data.py", ".env"):
                self.assertFalse((output / name).exists())
            with self.assertRaisesRegex(RuntimeError, "does not match"):
                package(site, output, "different")
            summary_path=site / "study-home-metrics.json"
            original=summary_path.read_bytes()
            summary_path.write_text(json.dumps({"sourceCommit":"candidate","homeSummary":True,"totals":{"mcq":999}}),encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "Home inventory does not match"):
                package(site, output, "candidate")
            summary_path.write_bytes(original)
            (site / REQUIRED[-1]).unlink()
            with self.assertRaisesRegex(RuntimeError, "Missing required"):
                package(site, output, "candidate")

    def test_typed_master_exact_packaging_and_noindex(self):
        # Synthetic bytes only; actual clinical questions are never generated here.
        with tempfile.TemporaryDirectory() as temp:
            site=Path(temp)/"website"
            for name in REQUIRED:
                p=site/name
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_text(json.dumps({"sourceCommit":"fixture"}) if p.suffix==".json" else "fixture",encoding="utf-8")
            (site/"study-home-metrics.json").write_text(json.dumps({"sourceCommit":"fixture","homeSummary":True}),encoding="utf-8")
            data=b'{"synthetic":true}'
            digest=hashlib.sha256(data).hexdigest()
            directory=site/"master-json-data"
            directory.mkdir()
            target=directory/(digest+".json")
            target.write_bytes(data)
            record={"format":"nursing-json-v1","payloadDigest":digest,"payloadBytes":len(data)}
            metrics=site/"study-metrics.json"
            def write(rows):metrics.write_text(json.dumps({"sourceCommit":"fixture","masterSeries":{"records":rows}}),encoding="utf-8")
            write([record])
            out=Path(temp)/"out";out.mkdir()
            package(site,out,"fixture")
            self.assertEqual((out/"master-json-data"/target.name).read_bytes(),data)
            headers=(out/"_headers").read_text(encoding="utf-8")
            verify_header_config(headers)
            for host in PUBLIC_ORIGINS:
                self.assertIsNone(public_rule(host+"/master-json-data/"+target.name))
                self.assertIn(host+"/master-json-data/*\n  X-Robots-Tag: noindex",headers)
            write([record,record])
            with self.assertRaisesRegex(RuntimeError,"Invalid typed master payload identity"):
                package(site,Path(temp)/"duplicate","fixture")
            write([{**record,"payloadBytes":2_000_001}])
            with self.assertRaisesRegex(RuntimeError,"Invalid typed master payload identity"):
                package(site,Path(temp)/"large","fixture")
            write([record]);target.write_bytes(data+b"x")
            with self.assertRaisesRegex(RuntimeError,"Typed master payload mismatch"):
                package(site,Path(temp)/"tamper","fixture")
            target.write_bytes(data);write([])
            with self.assertRaisesRegex(RuntimeError,"Unexpected typed master payload inventory"):
                package(site,Path(temp)/"orphan","fixture")


    def test_home_runtime_fallback_and_request_coalescing(self):
        source = Path(__file__).resolve().parents[2] / "website" / "home-metrics.test.cjs"
        subprocess.run(["node", str(source)], check=True)


class PublicIndexPolicyTest(unittest.TestCase):
    def test_bounded_patterns_fail_closed_on_unlisted_native_files(self):
        root = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as temp:
            site = Path(temp)
            for name in ("sitemap.xml", "robots.txt"):
                (site/name).write_bytes((root/"website"/name).read_bytes())
            for name in ("_headers", "404.html"):
                (site/name).write_bytes((root/"deployment/cloudflare"/name).read_bytes())
            urls = [p.text for p in ET.parse(site/"sitemap.xml").iter(
                "{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
            for url in urls:
                if "/nursing/" not in url and "/ssc/chapters/" not in url:
                    continue
                path = site / url.removeprefix(ORIGIN + "/") / "index.html"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('<html><head><link rel="canonical" href="' + url +
                                '"></head></html>', encoding="utf-8")
            (site/"study-directory.html").write_text('<html><head><link rel="canonical" href="'+ORIGIN+'/nursing/"><meta name="robots" content="noindex, follow">' + LIBRARY_ALIAS_SCRIPT + '</head></html>',encoding="utf-8")
            # Generate both Railway guides and the exact private paper/saved routes
            # using the real builder and a minimal reviewed summary fixture.
            (site/"exams.html").write_bytes((root/"website"/"exams.html").read_bytes())
            paper_id="rrb-level1-cen09-2025-cbt-mock-01"
            profile_id="rrb-level1-cen09-2025-cbt"
            (site/"railway-manifest.json").write_text(json.dumps({
                "schema":1,"exam":"railway","profileId":profile_id,"questionCount":100,
                "mocks":[{"id":paper_id,"title":"Railway Group D Level-1 CBT Mock 01","profileId":profile_id,
                          "questions":100,"minutes":90,"languages":["en","hi"]}]
            }),encoding="utf-8")
            spec=importlib.util.spec_from_file_location("railway_public_builder",root/"website"/"build-railway-landings.py")
            railway=importlib.util.module_from_spec(spec)
            spec.loader.exec_module(railway)
            railway.pages(site)
            validate_public_index_policy(site)
            for route in RAILWAY_PUBLIC_ROUTES:
                html=(site/route.lstrip("/")/"index.html").read_text()
                self.assertIn('id="railway-native-guide"',html)
                self.assertIn("100 questions in 90 minutes",html)
                self.assertIn('href="'+railway.NOTICE+'"',html)
                self.assertNotIn('content="noindex, follow"',html)
                self.assertNotIn('railway-native-paper',html)
            private=site/"railway/mock-tests"/paper_id/"result/index.html"
            original=private.read_text()
            private.write_text(original.replace('<meta name="robots" content="noindex, follow">',''))
            with self.assertRaisesRegex(ValueError,"Railway route must remain private"):
                validate_public_index_policy(site)
            private.write_text(original)
            public=site/"railway/mock-tests/index.html"
            original=public.read_text()
            public.write_text(original.replace("</head>", '<meta name="robots" content="noindex, follow"></head>'))
            with self.assertRaisesRegex(ValueError,"Railway public guide"):
                validate_public_index_policy(site)
            public.write_text(original)
            # The bounded rule only has an unknown-slug match at this one level,
            # but its asset must not exist. Live Pages should return noindex 404.
            missing = site/"nursing/not-a-real-chapter/index.html"
            self.assertFalse(missing.exists())
            for host in PUBLIC_ORIGINS:
                self.assertEqual(public_rule(host + "/nursing/not-a-real-chapter/"),
                                 host + "/nursing/:chapter/")
                self.assertIsNone(public_rule(host + "/nursing/not-a-real-chapter/private/"))
            missing.parent.mkdir()
            missing.write_text("Unexpected private page", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "chapter inventory differs"):
                validate_public_index_policy(site)
            missing.unlink()
            child = site/"ssc/chapters/quant-arithmetic/private.json"
            child.write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "chapter inventory differs"):
                validate_public_index_policy(site)
            child.unlink()
            headers = (site/"_headers").read_text()
            with self.assertRaisesRegex(ValueError, "Unexpected public-index"):
                verify_header_config(headers + "\nhttps://unknown.justmockai.com/\n  ! X-Robots-Tag\n")
            with self.assertRaisesRegex(ValueError, "Unexpected public-index"):
                verify_header_config(headers.replace("/nursing/:chapter/", "/nursing/*"))
            with self.assertRaisesRegex(ValueError, "Unexpected public-index"):
                verify_header_config(headers + "\nhttps://justmockai.com/railway/\n  ! X-Robots-Tag\n")
            with self.assertRaisesRegex(ValueError, "Unexpected public-index"):
                verify_header_config(headers + "\nhttps://www.justmockai.com/railway/mock-tests/*\n  ! X-Robots-Tag\n")
            with self.assertRaisesRegex(ValueError, "at most 100"):
                verify_header_config(headers+"".join(
                    f"\n/unreviewed-{i}\n  X-Robots-Tag: noindex\n" for i in range(101)))
            with self.assertRaisesRegex(ValueError, "Fingerprint cache rule"):
                verify_header_config(headers.replace("max-age=31536000, immutable", "max-age=0"))
            with self.assertRaisesRegex(ValueError, "Unexpected header rule"):
                verify_header_config(headers.replace("/_static/*", "/*/assets/*"))
            with self.assertRaisesRegex(ValueError, "Unexpected public-index"):
                verify_header_config(headers.replace("  Cache-Control: public, max-age=31536000, immutable", "  ! X-Robots-Tag"))
            (site/"robots.txt").write_text("Sitemap: https://sarkaripe.pages.dev/sitemap.xml\n")
            with self.assertRaisesRegex(ValueError, "www sitemap"):
                validate_public_index_policy(site)
            (site/"robots.txt").write_bytes((root/"website"/"robots.txt").read_bytes())
            (site/"404.html").write_text("<html><head></head></html>")
            with self.assertRaisesRegex(ValueError, "404 must remain noindex"):
                validate_public_index_policy(site)


class LibraryAliasTest(unittest.TestCase):
    def test_alias_is_native_noindex_and_source_unchanged(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/"nursing").mkdir()
            native=root/"nursing/index.html"
            fixture='<html><head><base href="../"><link rel="canonical" href="'+ORIGIN+'/nursing/"></head><body><a href="./nursing/#main">Skip</a><section id="library"></section></body></html>'
            native.write_text(fixture,encoding="utf-8")
            alias=root/"study-directory.html";alias.write_text("old directory",encoding="utf-8")
            apply_library_alias(root)
            self.assertEqual(native.read_text(encoding="utf-8"),fixture)
            actual=alias.read_text(encoding="utf-8")
            self.assertEqual(actual.count(LIBRARY_ALIAS_SCRIPT),1)
            self.assertIn('<base href="./">',actual)
            self.assertIn('<meta name="robots" content="noindex, follow">',actual)
            self.assertIn('href="./study-directory#main"',actual)
            self.assertEqual(actual.count('href="'+ORIGIN+'/nursing/"'),1)
            self.assertIn('id="library"',actual)


class StartupPackagingTest(unittest.TestCase):
    def test_branded_interactive_entry_startup_assets_and_trust(self):
        """Package actual entry HTML, apply production branding/trust, and
        preserve the early loading hook before deferred workspace scripts."""
        source = Path(__file__).resolve().parents[2] / "website"
        entries = ("index.html", "exams.html", "master-series.html")
        assets = ("exam-registry.js", "studio.css", "brand.css", "favicon.svg",
                  "app.js", "progress.js", "study-ui.js", "learning-insights.js",
                  "study-backup.js")
        with tempfile.TemporaryDirectory() as temp:
            site, output = Path(temp) / "website", Path(temp) / "out"
            output.mkdir()
            for name in REQUIRED:
                p = site / name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(json.dumps({"sourceCommit": "candidate"}) if
                             p.suffix == ".json" else "source fixture", encoding="utf-8")
            (site / "study-home-metrics.json").write_text(json.dumps({"sourceCommit": "candidate", "homeSummary": True}),encoding="utf-8")
            for name in set(entries + HTML_FILES + assets) - {"404.html"}:
                (site/name).write_bytes((source/name).read_bytes())
            package(site, output, "candidate")
            apply_trust_footers(output)
            with patch.dict("os.environ", {"CF_PAGES": "1", "CF_PAGES_BRANCH": "main"}):
                brand(output)
                add_search_console_verification(output)
            for name in ("exam-registry.js", "studio.css", "brand.css"):
                self.assertEqual((output/name).read_bytes(), (source/name).read_bytes())
            for name in entries:
                html = (output/name).read_text(encoding="utf-8")
                # Mount must be the first executable body element, not a deferred
                # script after the old navigation/main has already been parsed.
                self.assertRegex(html, r'<body\b[^>]*>\s*<script>window\.SarkariPeExams\?\.mountStartup\(\)</script>')
                self.assertEqual(html.count("mountStartup()"), 1, name)
                for ref in ("exam-registry.js?v=11-special-native-json-master",
                            "studio.css?v=18.10-centered-ready-justmockai",
                            "brand.css?v=2-violet-justmockai", "favicon.svg?v=3-justmockai"):
                    self.assertIn(ref, html, name)
                self.assertIn('JustMock<span class="brand-accent">AI</span>', html, name)
                self.assertNotIn('Sarkari<span class="brand-accent">Pe</span>', html, name)
                self.assertEqual(html.count(NOTICE), 1, name)
                self.assertEqual(html.count(LINK), 1, name)
                if name != "master-series.html":
                    self.assertEqual(html.count(SEARCH_CONSOLE_TAG), 1, name)
            headers=(output/"_headers").read_text(encoding="utf-8")
            self.assertIn("frame-ancestors 'none'; object-src 'none'; base-uri 'self'", headers)
            self.assertIn("X-Frame-Options: DENY", headers)
            self.assertIn("camera=(self), fullscreen=(self), microphone=(), geolocation=()", headers)
            self.assertTrue(headers.startswith("/*\n"))
            self.assertIn("  X-Robots-Tag: noindex\n", headers)


class TrustFooterTest(unittest.TestCase):
    def test_existing_footer_and_utility(self):
        original = '<html><body><footer class="sarkaripe-footer"><span class="footer-brand-line"><strong>Sarkari<span>Pe</span></strong> · Independent study resource</span><nav class="site-policy-links"><a href="/contact">Contact</a></nav></footer></body></html>'
        for raw in (original, '<html><body><main>Utility</main></body></html>'):
            final = add_trust_footer(raw)
            self.assertEqual(final.count(NOTICE), 1)
            self.assertEqual(final.count(LINK), 1)
            self.assertEqual(final.count('<footer'), 1)
            self.assertIn('href="/contact"', final)
            self.assertEqual(add_trust_footer(final), final)


class SearchConsoleTest(unittest.TestCase):
    def test_production_only_and_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            site = Path(temp)
            originals = {
                "index.html": "<html><head><title>Home</title></head><body>Practice</body></html>",
                "exams.html": "<html><head><title>Exams</title></head><body>All exams</body></html>",
            }
            for name, original in originals.items():
                (site / name).write_text(original, encoding="utf-8")
            for env in ({}, {"CF_PAGES": "1", "CF_PAGES_BRANCH": "preview"},
                        {"CF_PAGES_BRANCH": "main"}):
                with patch.dict("os.environ", env, clear=True):
                    add_search_console_verification(site)
                for name, original in originals.items():
                    self.assertEqual((site / name).read_text(encoding="utf-8"), original)
            with patch.dict("os.environ", {"CF_PAGES": "1", "CF_PAGES_BRANCH": "main"}, clear=True):
                add_search_console_verification(site)
                add_search_console_verification(site)
                for name, original in originals.items():
                    result = (site / name).read_text(encoding="utf-8")
                    self.assertEqual(result.count(SEARCH_CONSOLE_TAG), 1)
                    self.assertIn(SEARCH_CONSOLE_TAG, result.split("</head>")[0])
                    self.assertEqual(result.replace("  " + SEARCH_CONSOLE_TAG + "\n", ""), original)


class SeoMetadataTest(unittest.TestCase):
    def test_exam_hub_breadcrumbs(self):
        for path, parent in (("/ssc/", "/exams?exam=all"), ("/railway/", "/exams?exam=all"),
                             ("/nursing/", "/?exam=nursing")):
            graph = schema_for(path, "Title", ORIGIN + path, "Description", "Exam")["@graph"]
            self.assertEqual(graph[2]["breadcrumb"]["@id"], graph[3]["@id"])
            self.assertEqual([item["item"] for item in graph[3]["itemListElement"]],
                             [ORIGIN + parent, ORIGIN + path])
            self.assertEqual([item["position"] for item in graph[3]["itemListElement"]], [1, 2])

    def test_canonical_social_schema_and_private_boundary(self):
        with tempfile.TemporaryDirectory() as temp:
            site = Path(temp)
            (site / "seo-share.png").write_bytes(b"image fixture")
            urls = [ORIGIN + "/?exam=nursing", ORIGIN + "/exams?exam=all",
                    ORIGIN + "/nursing/nursing-foundations/"]
            (site / "sitemap.xml").write_text(
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
                ''.join('<url><loc>' + url + '</loc></url>' for url in urls) + '</urlset>')
            template = ('<html><head><title>{title}</title><meta name="description" content="Old">'
                        '{extra}</head><body><main><h1>{heading}</h1></main></body></html>')
            hub_script = '<script src="./exam-registry.js?v=1"></script>'
            paths = [site / "index.html", site / "exams.html",
                     site / "nursing/nursing-foundations/index.html"]
            for path, url in zip(paths, urls):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(template.format(title=path.name, heading="Nursing Foundations",
                    extra=hub_script if path.parent == site else '<link rel="canonical" href="' + url + '">'))
            private = site / "study-backup.html"
            private.write_text("must not change")
            add_seo_metadata(site)
            for path, url in zip(paths, urls):
                value = path.read_text()
                parsed = Head()
                parsed.feed(value)
                self.assertEqual(parsed.canonicals, [url] if path.parent != site else [])
                self.assertEqual(parsed.meta["og:url"], url)
                self.assertEqual(parsed.meta["og:site_name"], "JustMockAI")
                self.assertEqual(parsed.meta["og:image"], ORIGIN + "/seo-share.png?v=3-justmockai-violet")
                self.assertEqual(parsed.meta["og:image:alt"], "JustMockAI free exam preparation")
                self.assertEqual(parsed.meta["twitter:card"], "summary_large_image")
                self.assertTrue(130 <= len(parsed.meta["description"]) <= 160)
                data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', value).group(1))
                self.assertEqual(data["@context"], "https://schema.org")
                self.assertEqual(data["@graph"][0]["name"], "JustMockAI")
                self.assertEqual(data["@graph"][1]["name"], "JustMockAI")
                self.assertEqual(data["@graph"][2]["url"], url)
                self.assertEqual("BreadcrumbList" in [x["@type"] for x in data["@graph"]], path.parent != site)
                if path.parent == site:
                    self.assertLess(value.index('property="og:url"'), value.index(hub_script))
            originals = [path.read_text() for path in paths]
            add_seo_metadata(site)
            self.assertEqual([path.read_text() for path in paths], originals)
            self.assertEqual(private.read_text(), "must not change")

    def test_exact_rendered_shared_route_canonicals(self):
        script = Path(__file__).resolve().parents[2] / "website/exam-registry.js"
        subprocess.run(["node", "-e", '''
const assert = require('node:assert/strict');
require(process.argv[1]);
const E = globalThis.SarkariPeExams;
function boot(serving, path, entry, expected, noindex, schema) {
  const nodes = new Map();
  const head = {
    querySelector(q) {
      if(q === 'link[rel="canonical"]') return nodes.get('canonical');
      if(q === 'meta[name="robots"]') return nodes.get('robots');
      if(q === 'meta[name="description"]') return nodes.get('description');
      if(q === 'meta[property="og:url"]') return nodes.get('social');
    },
    append(node) { nodes.set(node.rel || node.name, node); },
    querySelectorAll(q) {
      return q === 'script[type="application/ld+json"]' && nodes.has('schema')
        ? [{remove(){nodes.delete('schema')}}] : [];
    }
  };
  nodes.set('schema', {}); nodes.set('description', {}); nodes.set('social', {});
  global.document = {head,documentElement:{dataset:{}},createElement(){return {}}};
  global.location = {href:serving+path,replace(){throw Error('Unexpected redirect')}};
  global.localStorage = {getItem(){return 'all'},setItem(){}};
  E.boot(entry);
  assert.equal(nodes.get('canonical').href, expected);
  assert.equal(nodes.get('social').content, expected);
  assert.equal(nodes.get('robots')?.content, noindex ? 'noindex, follow' : undefined);
  assert.equal(nodes.has('schema'), schema);
}
const origin='https://www.justmockai.com';
for(const serving of [origin,'https://justmockai.com','https://sarkaripe.pages.dev']){
 const u=new URL(serving+'/nursing-progress/mocks/?chapter=Nursing-Foundations&kind=mcq&doc=private&status=done');
 assert.equal(E.resolve(u,'ssc').view,'progress');assert.equal(E.resolve(u,'ssc').id,'nursing');
 assert.equal(E.progressView(u).kind,'mock');assert.deepEqual([...E.progressParams(u)],[['progress','1'],['kind','mock'],['chapter','Nursing-Foundations'],['status','done']]);
 assert.equal(E.progressParams(new URL(serving+'/nursing-progress/private/')),null);
 const ssc=new URL(serving+'/ssc-progress/practice/?chapter=ga-history&kind=mock');
 assert.equal(E.resolve(ssc,'nursing').id,'ssc');assert.equal(E.resolve(ssc,'nursing').view,'progress');
 assert.deepEqual([...E.progressParams(ssc)],[['progress','1'],['kind','mcq'],['chapter','ga-history']]);
 assert.equal(E.progressParams(new URL(serving+'/ssc-progress/videos/')),null);
 assert.equal(E.progressHref('ssc','mcq',{chapter:'ga-history'}),'./ssc-progress/practice/?chapter=ga-history');
 assert.equal(E.progressHref('nursing','',{chapter:'Nursing-Foundations'}),'./nursing-progress/chapters/nursing-foundations/');
 assert.equal(E.progressHref('ssc','',{chapter:'ga-history'}),'./ssc-progress/chapters/ga-history/');
 assert.equal(E.progressParams(new URL(serving+'/nursing-progress/chapters/nursing-foundations/?chapter=Respiratory-System')).get('chapter'),'Nursing-Foundations');
 assert.equal(E.progressParams(new URL(serving+'/ssc-progress/chapters/ga-history/?chapter=ga-polity')).get('chapter'),'ga-history');
 assert.equal(E.progressParams(new URL(serving+'/nursing-progress/chapters/not-real/')),null);
}
for (const serving of [origin,'https://justmockai.com','https://sarkaripe.pages.dev','https://hash.sarkaripe.pages.dev']) {
  const u=new URL(serving+'/nursing/?q=Respiratory&doc=private&progress=1');
  const r=E.resolve(u,'ssc');
  assert.equal(r.id,'nursing');assert.equal(r.view,'library');assert.equal(r.native.path,'/nursing/');
  assert.equal(r.explicit,null);assert.equal(r.legacy,false);
  assert.deepEqual([...E.libraryParams(u)],[['library','1'],['q','Respiratory']]);
  assert.equal(E.libraryParams(new URL(serving+'/nursing/nursing-foundations/')),null);
  assert.equal(E.libraryParams(new URL(serving+'/nursing/?q=a&q=b')).has('q'),false);
  assert.equal(E.resolve(new URL(serving+'/study-directory.html'),'ssc').native.path,'/nursing/');
  assert.equal(E.href('nursing','library'),'./nursing/');
}
for (const serving of [origin,'https://justmockai.com','https://sarkaripe.pages.dev','https://hash.sarkaripe.pages.dev']) {
boot(serving,'/?exam=nursing','nursing',origin+'/?exam=nursing',false,true);
boot(serving,'/exams?exam=all','shared',origin+'/exams?exam=all',false,true);
boot(serving,'/?library=1','nursing',origin+'/nursing/',true,false);
boot(serving,'/?saved=1','nursing',origin+'/?exam=nursing',true,false);
boot(serving,'/exams?exam=ssc','shared',origin+'/ssc/',true,false);
boot(serving,'/exams?exam=ssc&library=1&chapter=quant-arithmetic','shared',origin+'/exams?exam=ssc&library=1',true,false);
boot(serving,'/exams?exam=ssc&saved=1','shared',origin+'/exams?exam=ssc',true,false);
boot(serving,'/exams?exam=ssc&mocks=1&series=cgl-2026-tier1&mock=cgl-2026-tier1-mock-01','shared',origin+'/exams?exam=ssc&mocks=1',true,false);
boot(serving,'/?doc=Chapters%2FNursing-Foundations%2FREADME.md','nursing',origin+'/nursing/nursing-foundations/',false,false);
boot(serving,'/?doc=Chapters%2FNursing-Foundations%2FMCQs%2FBank.md','nursing',origin+'/nursing/nursing-foundations/',true,false);
boot(serving,'/?doc=Chapters%2FUnknown%2FMCQs%2FBank.md','nursing',origin+'/nursing/',true,false);
boot(serving,'/exams?exam=ssc&mocks=1&series=cgl-2026-tier1&mock=cgl-2026-tier1-mock-01&attempt=private-attempt','shared',origin+'/exams?exam=ssc&mocks=1',true,false);
}
for (const serving of [origin,'https://justmockai.com','https://sarkaripe.pages.dev']) {
  let destination;
  global.document={head:null,documentElement:{dataset:{}}};
  global.location={href:serving+'/?exam=ssc&mocks=1&series=series-1&mock=mock-1&attempt=existing-attempt',replace(value){destination=new URL(value)}};
  E.boot('nursing');
  assert.equal(destination.origin,serving);
  assert.equal(destination.pathname,'/exams.html');
  assert.equal(E.routeParams(destination).get('mock'),'mock-1');
  assert.equal(E.routeParams(destination).get('attempt'),'existing-attempt');
  assert.equal(destination.searchParams.get('attempt'),'existing-attempt');
  assert.equal(destination.searchParams.get('series'),'series-1');
  for (const [path,view,chapter] of [['/ssc/index.html','home',null],['/ssc/mock-tests/index.html','mocks',null],['/ssc/chapters/quant-geometry/index.html','library','quant-geometry']]) {
    const u=new URL(serving+path+'?topic=triangle-midsegments');
    const r=E.resolve(u,'nursing');assert.equal(r.id,'ssc');assert.equal(r.view,view);assert.equal(r.native.path,path.replace(/index[.]html$/,''));
    assert.equal(E.routeParams(u).get('chapter'),chapter);if(chapter)assert.equal(E.routeParams(u).get('topic'),'triangle-midsegments');
  }
}
const project='https://lazyinvestor1209.github.io/aiims-norcet-staff-nurse-resources/';
for (const [suffix,view,chapter] of [['ssc/','home',null],['ssc/mock-tests/','mocks',null],['ssc/chapters/quant-geometry/index.html','library','quant-geometry']]) {
  const u=new URL(suffix+'?topic=triangle-midsegments',project);
  const r=E.resolve(u,'nursing');
  assert.equal(r.id,'ssc');assert.equal(r.view,view);
  assert.equal(r.native.path,'/'+suffix.replace(/index[.]html$/,''));
  const p=E.routeParams(u);
  assert.equal(p.get('chapter'),chapter);if(chapter)assert.equal(p.get('topic'),'triangle-midsegments');
}
assert.equal(E.resolve(new URL('/unknown/ssc/',project),'nursing').native,undefined);
for(const root of [origin+'/',project]){
 const direct=new URL('norcet/mock-tests/',root),selected=E.resolve(direct,'ssc');
 assert.equal(selected.id,'nursing');assert.equal(selected.view,'mocks');assert.equal(selected.native.path,'/norcet/mock-tests/');
 const paper=E.resolve(new URL('norcet/mock-tests/mock-004/?exam=ssc',root),'ssc');
 assert.equal(paper.id,'nursing');assert.equal(paper.native.paperId,'mock-004');
 const result=new URL('norcet/mock-tests/mock-004/result/',root),nr=E.resolve(result,'ssc');
 assert.equal(nr.native.paperId,'mock-004');assert.equal(nr.native.result,true);
 const sr=new URL('ssc/mock-tests/cgl-2026-tier1-mock-01/result/?attempt=ignored',root);
 assert.equal(E.routeParams(sr).get('series'),'cgl-2026-tier1');assert.equal(E.routeParams(sr).get('mock'),'cgl-2026-tier1-mock-01');
 assert.equal(E.routeParams(sr).get('result'),'1');assert.equal(E.routeParams(sr).get('attempt'),null);
 assert.equal(E.sscMockHref('cgl-2026-tier1','cgl-2026-tier1-mock-01',true),'./ssc/mock-tests/cgl-2026-tier1-mock-01/result/');
 const recovered=new URL(E.sscSavedHref('cgl-2026-tier1','cgl-2026-tier1-mock-999',true),root);
 assert.equal(E.routeParams(recovered).get('saved-paper'),'1');assert.equal(E.routeParams(recovered).get('mock'),'cgl-2026-tier1-mock-999');assert.equal(E.routeParams(recovered).get('result'),'1');
 recovered.searchParams.append('result','1');assert.deepEqual(E.routeParams(recovered).getAll('result'),['1','1']);
 assert.equal(new URL('../../',direct).href,root);
}
const active={path:'Mock-Tests/NORCET-Mains-Test-Series-004-160-v2.md',profile:'norcet-mains-practice',number:4};
assert.equal(E.masterPublicId(active),'mock-004');
assert.equal(E.masterPublicHref(active),'./norcet/mock-tests/mock-004/');
assert.equal(E.masterPublicId({...active,path:'Mock-Tests/NORCET-Mains-Test-Series-004-160.md'}),'mock-004');
assert.equal(E.masterPublicId({...active,archived:true}),null);
assert.equal(E.masterPathAlias(active.path),'mains-004-v2');
assert.equal(E.masterAliasSource('mains-004-v2'),active.path);
assert.equal(E.masterAliasSource('mains-004-v1'),'Mock-Tests/NORCET-Mains-Test-Series-004-160.md');
assert.notEqual(E.masterPathAlias(active.path),E.masterPathAlias('Mock-Tests/NORCET-Mains-Test-Series-004-160.md'));
assert.equal(E.masterAliasSource('prelims-001-v1'),'Mock-Tests/NORCET-12-Staff-Nurse-Test-Series-001-100.md');
for(const bad of ['../private.md','mains-004-v01','mains-004-v1.md','mains-004-v100','unavailable'])assert.equal(E.masterAliasSource(bad),null);
assert.equal(E.masterPublicId({...active,number:5}),null);
assert.equal(E.masterPublicId({...active,path:'../private.md'}),null);
assert.equal(E.resolve(new URL('/norcet/mock-tests/mock-000/',origin),'ssc').native,undefined);
let projectDestination;
global.document={head:null,documentElement:{dataset:{}}};
global.location={href:project+'?exam=ssc&mocks=1&series=series-1&mock=mock-1&attempt=existing-attempt',replace(value){projectDestination=new URL(value)}};
E.boot('nursing');
assert.equal(projectDestination.pathname,'/aiims-norcet-staff-nurse-resources/exams.html');
assert.equal(E.routeParams(projectDestination).get('series'),'series-1');
assert.equal(E.routeParams(projectDestination).get('mock'),'mock-1');
assert.equal(E.routeParams(projectDestination).get('attempt'),'existing-attempt');
''', str(script)], check=True)



class SscLandingTest(unittest.TestCase):
    def test_reviewed_examples_inventory_metadata_and_idempotence(self):
        root = Path(__file__).resolve().parents[2]
        builder_path = root/"website/build-ssc-landings.py"
        spec = importlib.util.spec_from_file_location("ssc_landings", builder_path)
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        source = root/"content/ssc"
        index = json.loads((source/"source-index.json").read_text(encoding="utf-8"))
        guides_path = root/"deployment/ssc/chapter-landing-guides.json"
        guides = json.loads(guides_path.read_text(encoding="utf-8"))["chapters"]
        def read(ref):
            raw = (source/ref["path"]).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), ref["sha256"])
            return json.loads(raw)
        qs = [q for ref in index["questionBatches"] for q in read(ref)]
        mocks = [read(ref) for ref in index["mockManifests"]]
        expectations = index["expectedCounts"]
        data = {"schema": 1, "exam": "ssc", "chapters": index["chapters"],
                "questions": qs, "mocks": mocks, **{k:v for k,v in expectations.items() if k != "mockCount"}}
        by_id = {q["id"]:q for q in qs}
        paths = builder.public_paths([c["id"] for c in index["chapters"]])
        self.assertEqual(len(paths), 21)
        with tempfile.TemporaryDirectory() as temp:
            site = Path(temp)
            (site/"ssc-catalog.json").write_text(json.dumps(data), encoding="utf-8")
            for name in ("sitemap.xml", "index.html", "exams.html", "editorial.html", "contact.html",
                         "about.html", "privacy.html", "terms.html", "study-directory.html", "seo-share.png"):
                (site/name).write_bytes((root/"website"/name).read_bytes())
            (site/"nursing").mkdir()
            (site/"nursing/index.html").write_text("<h1>Native library fixture</h1>",encoding="utf-8")
            builder.build(site, guides_path)
            first = {p.relative_to(site).as_posix(): p.read_bytes() for p in (site/"ssc").rglob("*.html")}
            self.assertEqual(len(first), len(paths)+1+2*len(mocks)+len({m['seriesId'] for m in mocks}))
            builder.build(site, guides_path)
            self.assertEqual(first, {p.relative_to(site).as_posix(): p.read_bytes()
                                     for p in (site/"ssc").rglob("*.html")})
            all_html = "".join(x.decode() for x in first.values())
            self.assertNotIn("study-directory", all_html)
            self.assertIn('href="./nursing/"', first["ssc/index.html"].decode())
            self.assertEqual(all_html.count('class="study-example"'), 0)
            self.assertNotIn("source-cache", all_html)
            self.assertNotIn("github.com/", all_html)
            for chapter in guides:
                html = first[f"ssc/chapters/{chapter}/index.html"].decode()
                self.assertNotIn('class="study-example"', html)
                self.assertNotIn('Answer and explanation', html)
                self.assertIn(guides[chapter]['intro'], unescape(html))
                self.assertIn(guides[chapter]['revision'], unescape(html))
                self.assertIn(guides[chapter]['mistake'], unescape(html))
                self.assertIn('Available practice topics', html)
                self.assertIn('Reviewed references:', html)
                self.assertEqual(html.count('href="https://ssc.gov.in/home/answer-key"'), 1)
                self.assertIn('may be time-limited', html)
                self.assertNotIn('pyq=1', html)
                for qid in guides[chapter]["sampleIds"]:
                    q = by_id[qid]
                    self.assertEqual(q["chapterId"], chapter)
                    self.assertTrue(q["reviewed"])
                    self.assertEqual(q["source"]["kind"], "original")
                    self.assertNotIn(q["text"], unescape(html))
                    self.assertNotIn("ABCD"[q["answer"]]+". "+q["options"][q["answer"]], unescape(html))
                    for reason in q['optionRationales']:
                        self.assertNotIn(reason, unescape(html))
                    for url, label in builder.reviewed_references(q):
                        self.assertIn(url, unescape(html))
                        self.assertIn(label, unescape(html))
            for mock in mocks:
                path=f"ssc/mock-tests/{mock['id']}/"
                self.assertIn(f'href="./{path}"',first["ssc/mock-tests/index.html"].decode())
                for suffix in ("index.html","result/index.html"):
                    private=first[path+suffix].decode()
                    self.assertIn('<meta name="robots" content="noindex, follow">',private)
                    self.assertIn('<link rel="canonical" href="https://www.justmockai.com/ssc/mock-tests/">',private)
            mts_mocks = [m for m in mocks if m["profileId"] == "mts-2025-cbe"]
            self.assertTrue(mts_mocks, "Reviewed MTS grouped-session candidate is required")
            mock_html = first["ssc/mock-tests/index.html"].decode()
            home_html = first["ssc/index.html"].decode()
            for label in ("SSC CGL", "SSC CHSL", "SSC MTS", "SSC CPO"):
                self.assertIn(label, builder.published_mock_families(mocks))
                self.assertIn(label, home_html)
                self.assertIn(label, mock_html)
            self.assertEqual(builder.published_mock_families([{"profileId": "cgl-test"}]), ["SSC CGL"])
            self.assertEqual(builder.published_mock_families([{"profileId": "irrelevant-profile"}]), [])
            for phrase in ("RRB NTPC and Group D", "IBPS and SBI", "SSC GD, police and state recruitment",
                           "not dedicated full mock tests for banking, railway, police or state-specific patterns"):
                self.assertIn(phrase, home_html)
            for href in ("https://www.rrbcdg.gov.in/", "https://www.ibps.in/",
                         "https://sbi.co.in/web/careers", "https://uppbpb.gov.in/"):
                self.assertIn(f'href="{href}" rel="noopener noreferrer"', home_html)
            self.assertIn('href="./ssc/chapters/quant-data-interpretation/"', home_html)
            self.assertNotIn("NEET mock test", home_html)
            self.assertNotIn("JEE mock test", home_html)
            self.assertIn("Session I: no negative marking; Session II: −1 incorrect", mock_html)
            self.assertNotIn("−None incorrect", mock_html)
            self.assertNotIn("−null incorrect", mock_html)
            # Exact source-backed comparison on the existing public hub only.
            profiles=builder.reviewed_mock_profiles()
            groups={}
            for mock in mocks: groups.setdefault(mock["seriesId"],[]).append(mock)
            self.assertEqual(mock_html.count('class="ssc-series-comparison"'),1)
            self.assertEqual(mock_html.count('class="ssc-comparison-row"'),len(groups))
            self.assertNotIn('class="ssc-series-comparison"',home_html)
            for pid,group in groups.items():
                profile=profiles[pid]
                row=re.search(r'<li class="ssc-comparison-row" data-ssc-series-profile="'+re.escape(pid)+r'">(.*?)</li>',mock_html,re.S).group(1)
                self.assertIn(f'href="./ssc/mock-tests/{pid}/"',row)
                self.assertIn(f'{len(group)} published {"mock" if len(group)==1 else "mocks"}',row)
                self.assertIn(f'{profile["questions"]} questions · {profile["minutes"]} minutes',row)
                self.assertIn(f'href="{profile["notice"]}" rel="noopener noreferrer"',row)
                private=first[f"ssc/mock-tests/{pid}/index.html"].decode()
                self.assertIn('<meta name="robots" content="noindex, follow">',private)
                self.assertIn('<link rel="canonical" href="https://www.justmockai.com/ssc/mock-tests/">',private)
                self.assertNotIn('class="ssc-series-comparison"',private)
            self.assertIn("Session I: 40 questions / 45 min",mock_html)
            self.assertIn("Session II: 50 questions / 45 min",mock_html)
            self.assertIn("no negative marking · qualifying subjects",mock_html)
            self.assertIn("−1 wrong",mock_html)
            self.assertIn("not a guarantee of the official 2027 pattern",mock_html)
            self.assertIn("Merit practice uses Session II (up to 150 marks)",mock_html)
            self.assertIn("counts include scheduled papers",mock_html)
            self.assertEqual(sum(map(len,groups.values())),len(mocks))
            if not any(pid.startswith("gd-") for pid in groups):
                self.assertNotIn('data-ssc-series-profile="gd-',mock_html)
            wrong={pid:[dict(group[0],minutes=group[0]["minutes"]+1)] for pid,group in list(groups.items())[:1]}
            with self.assertRaisesRegex(ValueError,"not bound to the published pattern"):
                builder.compare_mock_series(wrong,profiles)
            # Decoration checks the exact production URLs without requiring
            # copies of the other site's public pages in this isolated fixture.
            namespace = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
            xml = ET.parse(site/"sitemap.xml")
            current = {element.text for element in xml.iter(namespace+"loc")}
            self.assertTrue({ORIGIN+path for path in paths}.issubset(current))
            self.assertEqual({u for u in current if u.startswith(ORIGIN+"/ssc/")}, {ORIGIN+path for path in paths})
            (site/"sitemap.xml").write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
                ''.join(f'<url><loc>{ORIGIN+path}</loc></url>' for path in paths)+'</urlset>', encoding="utf-8")
            add_seo_metadata(site)
            decorated = {p.relative_to(site).as_posix(): p.read_bytes() for p in (site/"ssc").rglob("*.html")}
            add_seo_metadata(site)
            self.assertEqual(decorated, {p.relative_to(site).as_posix(): p.read_bytes()
                                        for p in (site/"ssc").rglob("*.html")})
            for path in paths:
                content = (site/(path.lstrip("/")+"index.html")).read_text()
                parsed = Head()
                parsed.feed(content)
                self.assertEqual(parsed.canonicals, [ORIGIN+path])
                self.assertEqual(parsed.meta["og:url"], ORIGIN+path)
                self.assertNotIn("noindex", parsed.meta.get("robots", ""))
                blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', content)
                self.assertEqual(len(blocks), 1)
                graph = json.loads(blocks[0])["@graph"]
                self.assertEqual(graph[2]["@type"], "CollectionPage")
                self.assertEqual([row["@type"] for row in graph].count("BreadcrumbList"), 1)
                self.assertEqual(graph[-1]["itemListElement"][-1]["item"], ORIGIN + path)


if __name__ == "__main__":
    unittest.main()
