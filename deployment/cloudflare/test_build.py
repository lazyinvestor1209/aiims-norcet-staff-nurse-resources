"""Small offline packaging test; the PR workflow also builds the complete checkout."""
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from build import package, REQUIRED
from build_sarkaripe import add_search_console_verification, SEARCH_CONSOLE_TAG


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


if __name__ == "__main__":
    unittest.main()
