import tempfile
import unittest
from pathlib import Path
from urllib.parse import urljoin
from crawler_links import StaticLinks, short_title, single_workspace_heading, repair_crawler_pages, known_redirects, validate_redirect_file, ORIGIN

class CrawlerLinksTest(unittest.TestCase):
    def test_crawlers_without_base_resolve_same_path(self):
        for route, base, href, expected in [
            ("/nursing/", "../", "./nursing/neonatal-nursing/", "/nursing/neonatal-nursing/"),
            ("/nursing/", "../", "./editorial.html", "/editorial.html"),
            ("/norcet/mock-tests/", "../../", "./norcet/mock-tests/mock-005/", "/norcet/mock-tests/mock-005/"),
            ("/norcet/mock-tests/", "../../", "./privacy.html", "/privacy.html"),
            ("/ssc/chapters/geometry/", "../../../", "./ssc/?x=1&amp;y=2#main", "/ssc/?x=1&y=2#main"),
        ]:
            with self.subTest(route=route, href=href):
                html = f'<head><base href="{base}"><script>const x=\'<a href="./private">\';</script></head>\n<a class="keep" href="{href}">Open</a><a href="#main">Skip</a><a href="https://ssc.gov.in/">Official</a>'
                result = StaticLinks(html, route).rewrite()
                links = StaticLinks(result, route).anchors
                self.assertEqual(links[0][2], expected)
                self.assertEqual(urljoin(ORIGIN+route, links[0][2]), ORIGIN+expected)
                self.assertIn('<script>const x=\'<a href="./private">\';</script>', result)
                self.assertIn('<a href="#main">Skip</a>', result)
                self.assertIn('<a href="https://ssc.gov.in/">Official</a>', result)

    def test_titles_preserve_subject_and_brand(self):
        for title in ("Nursing Chapter Library | Free NORCET & Staff Nurse Practice | JustMockAI",
                      "Immunology, Allergy and Rheumatology | Nursing MCQs & Revision | JustMockAI",
                      "Quantitative Aptitude and Data Interpretation | SSC Practice MCQs & Revision | JustMockAI"):
            result = short_title(title)
            self.assertLess(len(result), 70)
            self.assertTrue(result.endswith("JustMockAI"))
            self.assertTrue(result.startswith(title.split(" | ")[0]))
        self.assertEqual(short_title("About | JustMockAI"), "About | JustMockAI")

    def test_single_static_workspace_heading(self):
        html = '<section id="home"><h1>Home</h1></section>' + ''.join('<h1>'+str(i)+'</h1>' for i in range(5)) + '<h1 id="reader-title">Reader</h1>'
        result = single_workspace_heading(html)
        self.assertEqual(result.count("<h1"), 1)
        self.assertEqual(result.count("data-workspace-page-heading"), 7)
        self.assertIn('<h2 id="reader-title" data-workspace-page-heading>', result)

    def test_exact_legacy_redirects_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            for file in ("nursing/index.html", "nursing/neonatal-nursing/index.html",
                         "norcet/mock-tests/index.html", "norcet/mock-tests/mock-005/index.html",
                         "editorial.html", "privacy.html"):
                path = site / file
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("<html></html>")
            repair_crawler_pages(site)
            rules = (site/"_redirects").read_text()
            self.assertIn("/nursing/nursing/neonatal-nursing/ /nursing/neonatal-nursing/ 301", rules)
            self.assertIn("/norcet/mock-tests/norcet/mock-tests/mock-005/ /norcet/mock-tests/mock-005/ 301", rules)
            self.assertIn("/nursing/editorial.html /editorial 301", rules)
            self.assertNotIn("*", rules)
            self.assertNotIn("unknown", rules)
            expected = known_redirects(site)
            file = site / "_redirects"
            self.assertEqual(file.read_bytes(), ("\n".join(f"{source} {dest} 301" for source, dest in sorted(expected.items())) + "\n").encode("utf-8"))
            self.assertEqual(len(rules.splitlines()), len(expected))
            self.assertIn("/nursing/nursing/neonatal-nursing /nursing/neonatal-nursing/ 301", rules.splitlines())
            self.assertIn("/norcet/mock-tests/privacy.html /privacy 301", rules.splitlines())
            validate_redirect_file(site)
            # The production defect: literal backslash-n rather than actual LF.
            file.write_bytes(file.read_bytes().replace(b"\n", b"\\n"))
            with self.assertRaisesRegex(ValueError, "real LF-separated lines"):
                validate_redirect_file(site)
            file.write_text("/nursing/nursing/neonatal-nursing/ /nursing/neonatal-nursing/ 301\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "does not match exact legacy inventory"):
                validate_redirect_file(site)

if __name__ == "__main__":
    unittest.main()
