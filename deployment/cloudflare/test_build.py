"""Small offline packaging test; the PR workflow also builds the complete checkout."""
import json
import tempfile
import unittest
from pathlib import Path
from build import package, REQUIRED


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
                      "study-directory", "master-series", "robots.txt", "sitemap.xml")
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


if __name__ == "__main__":
    unittest.main()
