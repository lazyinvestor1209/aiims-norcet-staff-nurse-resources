"""Small offline packaging test; the PR workflow also builds the complete checkout."""
import json
import tempfile
import shutil
import subprocess
import unittest
from unittest.mock import patch
from pathlib import Path
from build import package, REQUIRED
from build_sarkaripe import add_search_console_verification, SEARCH_CONSOLE_TAG, PUBLIC_HOST
from seo_routes import add_public_routes, ROUTES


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
            count, size = package(site, output, "candidate")
            self.assertEqual(count, len(REQUIRED) + 4)
            self.assertGreater(size, 0)
            for name in REQUIRED:
                self.assertEqual((site / name).read_bytes(), (output / name).read_bytes())
            self.assertTrue((output / "404.html").exists())
            self.assertTrue((output / "_headers").exists())
            headers = (output / "_headers").read_text(encoding="utf-8")
            self.assertTrue(headers.startswith("/*\n"))
            self.assertIn("  X-Robots-Tag: noindex\n", headers)
            public = ("", "about", "editorial", "privacy", "terms", "contact",
                      "study-directory", "master-series", "robots.txt", "sitemap.xml",
                      "norcet", "norcet/mock-tests", "norcet/study-notes")
            for path in public:
                self.assertIn("https://sarkaripe.pages.dev/" + path +
                              "\n  ! X-Robots-Tag\n", headers)
            self.assertEqual(headers.count("! X-Robots-Tag"), len(public))
            self.assertNotIn("https://sarkaripe.pages.dev/*\n  ! X-Robots-Tag", headers)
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
            homepage = site / "index.html"
            original = "<html><head><title>Home</title></head><body>Practice</body></html>"
            homepage.write_text(original, encoding="utf-8")
            for env in ({}, {"CF_PAGES": "1", "CF_PAGES_BRANCH": "preview"},
                        {"CF_PAGES_BRANCH": "main"}):
                with patch.dict("os.environ", env, clear=True):
                    add_search_console_verification(site)
                self.assertEqual(homepage.read_text(encoding="utf-8"), original)
            with patch.dict("os.environ", {"CF_PAGES": "1", "CF_PAGES_BRANCH": "main"}, clear=True):
                add_search_console_verification(site)
                add_search_console_verification(site)
                result = homepage.read_text(encoding="utf-8")
                self.assertEqual(result.count(SEARCH_CONSOLE_TAG), 1)
                self.assertIn(SEARCH_CONSOLE_TAG, result.split("</head>")[0])
                self.assertEqual(result.replace("  " + SEARCH_CONSOLE_TAG + "\n", ""), original)


class PublicRoutesTest(unittest.TestCase):
    def test_same_frontend_and_canonical_routes(self):
        source = Path(__file__).resolve().parents[2] / "website"
        with tempfile.TemporaryDirectory() as temp:
            site = Path(temp)
            for filename in ("index.html", "master-series.html", "study-directory.html", "sitemap.xml"):
                shutil.copyfile(source / filename, site / filename)
            before = {name: (site / name).read_text(encoding="utf-8") for name, *_ in ROUTES}
            add_public_routes(site, PUBLIC_HOST, 20_000, 25 * 1024 * 1024)
            for name, target, route, *_ in ROUTES:
                alias = (site / target).read_text(encoding="utf-8")
                self.assertEqual(alias.count('rel="canonical"'), 1)
                self.assertIn(f'href="{PUBLIC_HOST}{route}"', alias)
                self.assertIn('name="description"', alias)
                body = alias.split("</head>", 1)[1]
                # Only link destinations may change; the visible interface is identical.
                self.assertEqual(body.replace(f'href="{route}#main"', 'href="#main"')
                                     .replace('href="/norcet/mock-tests"', 'href="master-series.html"'),
                                 before[name].split("</head>", 1)[1])
                self.assertEqual('<base href="/">' in alias, "/" in target)
                self.assertIn(f"<loc>{PUBLIC_HOST}{route}</loc>", (site / "sitemap.xml").read_text())
            self.assertEqual((site / "index.html").read_text(), before["index.html"])
            self.assertIn('href="' + PUBLIC_HOST + '/norcet/mock-tests"',
                          (site / "master-series.html").read_text())
            self.assertIn('href="' + PUBLIC_HOST + '/norcet/study-notes"',
                          (site / "study-directory.html").read_text())

    def test_exam_route_preference_and_legacy_links(self):
        script = Path(__file__).resolve().parents[2] / "website/exam-registry.js"
        subprocess.run(["node", "-e", """
const assert = require('node:assert/strict');
require(process.argv[1]);
const E = globalThis.SarkariPeExams;
for (const preference of ['all', 'ssc', 'nursing']) {
  const home = E.resolve(new URL('https://sarkaripe.pages.dev/norcet'), preference);
  assert.equal(home.id, 'nursing');
  assert.equal(home.view, 'home');
  assert.equal(home.explicit, null);
  const mocks = E.resolve(new URL('https://sarkaripe.pages.dev/norcet/mock-tests?paper=abc'), preference);
  assert.equal(mocks.id, 'nursing');
  assert.equal(mocks.view, 'mocks');
  assert.equal(E.resolve(new URL('https://sarkaripe.pages.dev/master-series.html'), preference).view, 'mocks');
  assert.equal(E.resolve(new URL('https://sarkaripe.pages.dev/?library=1'), preference).view, 'library');
  assert.equal(E.resolve(new URL('https://sarkaripe.pages.dev/?exam=nursing'), preference).id, 'nursing');
}
""", str(script)], check=True)


if __name__ == "__main__":
    unittest.main()
