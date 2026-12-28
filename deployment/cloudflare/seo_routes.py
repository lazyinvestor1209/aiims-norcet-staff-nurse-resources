"""Generate clean, crawlable URLs from the existing public SarkariPe HTML.

No new frontend, scoring engine, storage keys, question files or data copies.
Cloudflare Pages serves *.html at the corresponding extensionless URL.
"""
from html import escape
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROUTES = (
    ("index.html", "norcet.html", "/norcet",
     "AIIMS NORCET & Staff Nurse Preparation | SarkariPe",
     "Free nursing exam preparation with chapter-wise resources, mock tests and daily practice."),
    ("master-series.html", "norcet/mock-tests.html", "/norcet/mock-tests",
     "AIIMS NORCET Free Mock Test Series | SarkariPe",
     "Practise free NORCET full-syllabus mock tests in the existing timed test series and review your results."),
    ("study-directory.html", "norcet/study-notes.html", "/norcet/study-notes",
     "NORCET Nursing Study Notes and Chapter Directory | SarkariPe",
     "Browse existing nursing theory, MCQs, mock tests and previous-year or reported practice resources by chapter."),
)


def metadata(html, host, route, title, description, *, nested=False):
    if html.count("</head>") != 1 or html.count("<head>") != 1:
        raise RuntimeError("Expected exactly one HTML head")
    head, body = html.split("</head>", 1)
    # Alias entrypoints need the path-aware registry even if a browser cached v1.
    if route != "/norcet/study-notes":
        head = head.replace("exam-registry.js?v=1", "exam-registry.js?v=2-norcet-routes")
    head, n = re.subn(r"<title>[^<]*</title>", f"<title>{escape(title)}</title>", head)
    if n != 1:
        raise RuntimeError("Expected one page title")
    head = re.sub(r'<meta name="description"[^>]*>', "", head)
    head = re.sub(r'<link rel="canonical"[^>]*>', "", head)
    if nested:
        if re.search(r"<base\b", head, re.I):
            raise RuntimeError("Review pre-existing HTML base before generating a nested route")
        # All existing scripts, fetches, styles and relative navigation keep the original root.
        head = head.replace("<head>", '<head><base href="/">', 1)
        # Fragment-only links must stay on the current document, despite the root base.
        body = re.sub(r'href="(#[^"]*)"', lambda m: f'href="{route}{m[1]}"', body)
    head += f'\n<meta name="description" content="{escape(description, quote=True)}">\n'
    head += f'<link rel="canonical" href="{host}{route}">\n'
    return head + "</head>" + body


def add_public_routes(site, host, max_files, max_bytes):
    site = Path(site)
    for source, target, route, title, description in ROUTES:
        original = (site / source).read_text(encoding="utf-8")
        output = site / target
        if output.exists():
            raise RuntimeError(f"Route collision: {target}")
        # The legacy query-based homepage also serves the all-exams selector;
        # do not set its static canonical to Nursing.
        if source != "index.html":
            legacy = metadata(original, host, route, title, description)
            (site / source).write_text(legacy, encoding="utf-8")
        alias = metadata(original, host, route, title, description, nested="/" in target)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(alias, encoding="utf-8")

    # Update an existing crawlable link without changing its wording or appearance.
    for name in ("study-directory.html", "norcet/study-notes.html"):
        path = site / name
        html = path.read_text(encoding="utf-8")
        path.write_text(html.replace('href="master-series.html"', 'href="/norcet/mock-tests"'), encoding="utf-8")

    # Only change the public Cloudflare artifact; the source sitemap stays valid for existing builds.
    sitemap = site / "sitemap.xml"
    xml = sitemap.read_text(encoding="utf-8")
    for old, new in (("/master-series", "/norcet/mock-tests"), ("/study-directory", "/norcet/study-notes")):
        old_loc = f"<loc>{host}{old}</loc>"
        if xml.count(old_loc) != 1:
            raise RuntimeError(f"Expected one legacy sitemap entry: {old}")
        xml = xml.replace(old_loc, f"<loc>{host}{new}</loc>")
    xml = xml.replace("</urlset>", f"  <url><loc>{host}/norcet</loc></url>\n</urlset>")
    parsed = ET.fromstring(xml)
    urls = [n.text for n in parsed.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    if len(urls) != len(set(urls)) or not all(host + route in urls for _, _, route, _, _ in ROUTES):
        raise RuntimeError("Invalid or duplicate SEO sitemap routes")
    sitemap.write_text(xml, encoding="utf-8")
    files = [p for p in site.rglob("*") if p.is_file()]
    if len(files) > max_files or any(p.stat().st_size > max_bytes for p in files):
        raise RuntimeError("Public SEO routes exceed free-plan asset limits")
