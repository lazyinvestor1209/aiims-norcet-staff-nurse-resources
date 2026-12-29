"""Small offline packaging test; the PR workflow also builds the complete checkout."""
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from build import package, REQUIRED
from build_sarkaripe import add_search_console_verification, SEARCH_CONSOLE_TAG
from seo import add_seo_metadata, Head, ORIGIN
import re
import subprocess


class PackagingTest(unittest.TestCase):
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
            count, size = package(site, output, "candidate")
            self.assertEqual(count, len(REQUIRED) + 5)
            self.assertGreater(size, 0)
            for name in REQUIRED:
                self.assertEqual((site / name).read_bytes(), (output / name).read_bytes())
            self.assertTrue((output / "404.html").exists())
            self.assertTrue((output / "_headers").exists())
            headers = (output / "_headers").read_text(encoding="utf-8")
            self.assertTrue(headers.startswith("/*\n"))
            self.assertIn("  X-Robots-Tag: noindex\n", headers)
            public = ("", "exams", "about", "editorial", "privacy", "terms", "contact",
                      "study-directory", "norcet/mock-tests/", "robots.txt", "sitemap.xml")
            chapter_ids = ["anatomy-and-physiology","biochemistry-and-pathology","cardiovascular-system","child-health-nursing","communicable-and-tropical-diseases","community-health-nursing","emergency-and-critical-care-nursing","endocrine-system","eye-and-ent-nursing","fluids-electrolytes-and-acid-base","gastrointestinal-system","general-knowledge-and-aptitude","geriatric-nursing","gynecological-and-reproductive-nursing","hematology-and-blood-disorders","hepatobiliary-and-pancreatic-system","immunology-allergy-and-rheumatology","infection-control-and-microbiology","integumentary-system-and-burns","mental-health-nursing","musculoskeletal-system","neonatal-nursing","nervous-system","neurological-system","nursing-foundations","nursing-management-and-education","nursing-research-and-statistics","nutrition-and-dietetics","obstetric-and-midwifery-nursing","oncology-and-palliative-care","perioperative-nursing","pharmacology","professional-ethics-law-and-informatics","psychology-and-sociology","renal-and-urinary-system","respiratory-system"]
            public += tuple("nursing/" + chapter + "/" for chapter in chapter_ids)
            self.assertTrue((output / "nursing/nursing-foundations/index.html").is_file())
            self.assertFalse((output / "nursing/.generated-chapter-landings").exists())
            for path in public:
                self.assertIn("https://sarkaripe.pages.dev/" + path +
                              "\n  ! X-Robots-Tag\n", headers)
            self.assertEqual(headers.count("! X-Robots-Tag"), len(public))
            self.assertNotIn("https://sarkaripe.pages.dev/*\n  ! X-Robots-Tag", headers)
            self.assertNotIn("https://sarkaripe.pages.dev/nursing/*\n  ! X-Robots-Tag", headers)
            self.assertIn("https://sarkaripe.pages.dev/source-cache/*\n  X-Robots-Tag: noindex", headers)
            self.assertTrue((output / "exams/ssc/src/app.js").exists())
            for name in ("quiz.test.cjs", "build-site-data.py", ".env"):
                self.assertFalse((output / name).exists())
            with self.assertRaisesRegex(RuntimeError, "does not match"):
                package(site, output, "different")
            (site / REQUIRED[-1]).unlink()
            with self.assertRaisesRegex(RuntimeError, "Missing required"):
                package(site, output, "candidate")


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
                self.assertEqual(parsed.meta["twitter:card"], "summary_large_image")
                self.assertTrue(130 <= len(parsed.meta["description"]) <= 160)
                data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', value).group(1))
                self.assertEqual(data["@context"], "https://schema.org")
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
function boot(path, entry, expected, noindex, schema) {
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
  global.location = {href:'https://sarkaripe.pages.dev'+path,replace(){throw Error('Unexpected redirect')}};
  global.localStorage = {getItem(){return 'all'},setItem(){}};
  E.boot(entry);
  assert.equal(nodes.get('canonical').href, expected);
  assert.equal(nodes.get('social').content, expected);
  assert.equal(nodes.get('robots')?.content, noindex ? 'noindex, follow' : undefined);
  assert.equal(nodes.has('schema'), schema);
}
const origin='https://sarkaripe.pages.dev';
boot('/?exam=nursing','nursing',origin+'/?exam=nursing',false,true);
boot('/exams?exam=all','shared',origin+'/exams?exam=all',false,true);
boot('/?library=1','nursing',origin+'/?exam=nursing&library=1',true,false);
boot('/?saved=1','nursing',origin+'/?exam=nursing',true,false);
boot('/exams?exam=ssc','shared',origin+'/exams?exam=ssc',true,false);
boot('/?doc=Chapters%2FNursing-Foundations%2FREADME.md','nursing',origin+'/nursing/nursing-foundations/',false,false);
''', str(script)], check=True)


if __name__ == "__main__":
    unittest.main()
