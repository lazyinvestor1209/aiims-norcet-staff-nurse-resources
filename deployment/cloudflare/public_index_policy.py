"""Fail-closed build guards for the public www primary and two retained aliases.

Cloudflare Pages allows at most 100 _headers rules. Named placeholders match
only one path segment (not '/'), unlike splats. The two generated chapter
namespaces are the only bounded patterns; their complete packaged file
inventory is checked below. A missing chapter returns the noindex 404 page.
https://developers.cloudflare.com/pages/configuration/headers/#match-a-path
"""
from pathlib import Path
import json
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from seo import Head, route_file

PRIMARY_ORIGIN = "https://www.justmockai.com"
PUBLIC_ORIGINS = (PRIMARY_ORIGIN, "https://justmockai.com", "https://sarkaripe.pages.dev")
TOP_LEVEL = (
    "/", "/exams", "/about", "/editorial", "/privacy", "/terms", "/contact",
    "/disclaimer", "/study-directory", "/norcet/mock-tests/", "/robots.txt",
    "/sitemap.xml", "/ssc/", "/ssc/mock-tests/",
)
CHAPTER_PATTERNS = ("/nursing/:chapter/", "/ssc/chapters/:chapter/", "/ssc/exam-preparation/:chapter/")
PUBLIC_PATTERNS = TOP_LEVEL + CHAPTER_PATTERNS
CHAPTER_ROUTE = re.compile(r"/(?:nursing|ssc/chapters|ssc/exam-preparation)/[a-z0-9]+(?:-[a-z0-9]+)*/")
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def public_rule(url):
    """Offline representation of the exact-host header detach rules."""
    u = urlsplit(url)
    if f"{u.scheme}://{u.netloc}" not in PUBLIC_ORIGINS:
        return None
    for path in PUBLIC_PATTERNS:
        if ":chapter" in path:
            # The documented Pages placeholder doesn't match the delimiter '/'.
            if re.fullmatch(re.escape(path).replace(":chapter", r"[^/]+"), u.path):
                return f"{u.scheme}://{u.netloc}{path}"
        elif u.path == path:
            return f"{u.scheme}://{u.netloc}{path}"
    return None


def verify_header_config(headers):
    """Reject unknown detach rules or new path wildcards, and retain noindex."""
    blocks = {}
    rule = None
    for line in headers.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace():
            rule = line
            if rule in blocks:
                raise ValueError("Duplicate header rule: " + rule)
            blocks[rule] = []
        else:
            if rule is None:
                raise ValueError("Header directive without a rule")
            blocks[rule].append(line.strip())
        if len(line) > 2000:
            raise ValueError("Cloudflare header line exceeds limit")
    if len(blocks) > 100:
        raise ValueError("Cloudflare Pages supports at most 100 header rules")
    expected = {host + path for host in PUBLIC_ORIGINS for path in PUBLIC_PATTERNS}
    detached = {rule for rule, directives in blocks.items()
                if "! X-Robots-Tag" in directives}
    if detached != expected or any(blocks[rule] != ["! X-Robots-Tag"] for rule in expected):
        raise ValueError("Unexpected public-index header detach rule")
    if next(iter(blocks), "") != "/*" or blocks["/*"] != [
        "X-Content-Type-Options: nosniff",
        "Referrer-Policy: strict-origin-when-cross-origin",
        "Content-Security-Policy: frame-ancestors 'none'; object-src 'none'; base-uri 'self'",
        "X-Frame-Options: DENY",
        "Permissions-Policy: camera=(self), fullscreen=(self), microphone=(), geolocation=()",
        "X-Robots-Tag: noindex",
    ]:
        raise ValueError("Default noindex/security boundary is missing or changed")
    # Retain existing cache revalidation and noindex rules, no broad exceptions.
    private = {
        "/*", "/source-cache/*", "/study-metrics.json", "/study-home-metrics.json", "/site-catalog.json",
        *(host + "/source-cache/*" for host in PUBLIC_ORIGINS),
    }
    if set(blocks) != expected | private | {"/_static/*"}:
        raise ValueError("Unexpected header rule outside the reviewed public inventory")
    if blocks["/_static/*"] != ["Cache-Control: public, max-age=31536000, immutable"]:
        raise ValueError("Fingerprint cache rule must only set immutable caching")
    for rule in ("/source-cache/*", "/study-metrics.json", "/study-home-metrics.json", "/site-catalog.json"):
        if blocks[rule] != ["Cache-Control: no-cache"]:
            raise ValueError("Missing existing cache revalidation rule")
    for host in PUBLIC_ORIGINS:
        if blocks[host + "/source-cache/*"] != ["X-Robots-Tag: noindex"]:
            raise ValueError("Missing explicit raw-source noindex rule")


def verify_native_canonical_coverage(site, urls):
    """Discover omitted self-canonical HTML anywhere in the packaged public tree.

    A missing SEO declaration requires editorial review; never automatically
    detach noindex for private/preview pages or aliases.
    """
    listed = set(urls)
    for path in site.rglob("*.html"):
        relative = path.relative_to(site)
        if relative.parts[0] in {"source-cache", "media-cache", "_static"}:
            continue
        head = Head()
        head.feed(path.read_text(encoding="utf-8"))
        if "noindex" in (head.meta.get("robots") or "").lower():
            continue
        for canonical in head.canonicals:
            if not canonical or not canonical.startswith(PRIMARY_ORIGIN + "/"):
                continue
            try:
                _, target = route_file(site, canonical)
            except ValueError:
                continue
            if (target == path or (urlsplit(canonical).path.endswith(".html") and not urlsplit(canonical).query and site / urlsplit(canonical).path.lstrip("/") == path)) and canonical not in listed:
                raise ValueError("Public self-canonical HTML omitted from sitemap: " + canonical)


def validate_public_index_policy(site):
    """Ensure bounded chapter pattern cannot expose generated non-public files."""
    site = Path(site)
    verify_header_config((site / "_headers").read_text(encoding="utf-8"))
    urls = [p.text for p in ET.parse(site / "sitemap.xml").iter(SITEMAP_NS + "loc")]
    if not urls or len(urls) != len(set(urls)):
        raise ValueError("Empty or duplicate canonical sitemap")
    routes = set()
    expected_chapters = set()
    for url in urls:
        if not url or urlsplit(url).netloc != urlsplit(PRIMARY_ORIGIN).netloc or not public_rule(url):
            raise ValueError("Unexpected canonical sitemap URL: " + str(url))
        u = urlsplit(url)
        if u.fragment or (u.path in ("/", "/exams") and u.query !=
                          ("exam=nursing" if u.path == "/" else "exam=all")) or (
                          u.path not in ("/", "/exams") and u.query):
            raise ValueError("Unexpected public sitemap query or fragment: " + url)
        if u.path in ("/robots.txt", "/sitemap.xml"):
            raise ValueError("Sitemap cannot list itself or robots.txt as study pages")
        if CHAPTER_ROUTE.fullmatch(u.path):
            expected_chapters.add(u.path.lstrip("/") + "index.html")
        elif u.path not in TOP_LEVEL:
            raise ValueError("Invalid native public chapter slug: " + u.path)
        routes.add(u.path)
    if set(TOP_LEVEL) - {"/robots.txt", "/sitemap.xml"} != routes - {
            "/" + p.removesuffix("index.html") for p in expected_chapters}:
        raise ValueError("Missing exact native/top-level public sitemap routes")
    actual_chapters = set()
    for prefix in ("nursing", "ssc/chapters", "ssc/exam-preparation"):
        path = site / prefix
        if not path.is_dir():
            if prefix == "ssc/exam-preparation" and not any(p.startswith(prefix + "/") for p in expected_chapters):
                continue
            raise ValueError("Missing generated chapter namespace: " + prefix)
        actual_chapters.update(p.relative_to(site).as_posix()
                               for p in path.rglob("*") if p.is_file())
    catalog_path = site / "ssc-catalog.json"
    if catalog_path.is_file():
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        profiles = {mock["profileId"] for mock in catalog["mocks"]}
        expected_exam_pages = {"ssc/exam-preparation/" + profile + "/index.html" for profile in profiles}
        if expected_exam_pages != {p for p in expected_chapters if p.startswith("ssc/exam-preparation/")}:
            raise ValueError("Published SSC exam profile missing from sitemap")
    if actual_chapters != expected_chapters:
        raise ValueError("Packaged chapter inventory differs from public sitemap")
    for p in expected_chapters:
        head = Head()
        head.feed((site / p).read_text(encoding="utf-8"))
        if head.canonicals != [PRIMARY_ORIGIN + "/" + p.removesuffix("index.html")] or (
                "noindex" in head.meta.get("robots", "").lower()):
            raise ValueError("Unexpected generated chapter canonical: " + p)
    # Stable paper launches are intentionally private-to-indexing aliases.
    # Only the genuine shared catalog is a public canonical page.
    mock_dir=site/"norcet"/"mock-tests"
    if mock_dir.exists():
        series=json.loads((site/"study-metrics.json").read_text(encoding="utf-8"))["masterSeries"]
        expected={"index.html"}
        for row in series["records"]:
            mains=row["profile"]=="norcet-mains-practice"
            if not (mains or row["profile"]=="norcet-prelims-practice") or type(row["number"]) is not int or not 1<=row["number"]<=100:
                raise ValueError("Invalid NORCET launch identity")
            entry=("mock-" if mains else "prelims-mock-")+str(row["number"]).zfill(3)+"/index.html"
            if entry in expected:raise ValueError("Duplicate NORCET launch identity")
            expected.add(entry)
        actual={p.relative_to(mock_dir).as_posix() for p in mock_dir.rglob("*") if p.is_file()}
        if actual!=expected:raise ValueError("Packaged NORCET launch inventory differs from active mocks")
        for entry in sorted(expected-{"index.html"}):
            path=mock_dir/entry
            head=Head();head.feed(path.read_text(encoding="utf-8"))
            route="/norcet/mock-tests/"+entry.removesuffix("index.html")
            if head.canonicals!=[PRIMARY_ORIGIN+"/norcet/mock-tests/"] or "noindex" not in head.meta.get("robots","").lower() or any(public_rule(host+route) for host in PUBLIC_ORIGINS):
                raise ValueError("NORCET launch alias must remain noindex: "+entry)
    verify_native_canonical_coverage(site, urls)
    robots = (site / "robots.txt").read_text(encoding="utf-8")
    if [line.strip() for line in robots.splitlines() if line.lower().startswith("sitemap:")] != [
            "Sitemap: " + PRIMARY_ORIGIN + "/sitemap.xml"]:
        raise ValueError("robots.txt must name only the www sitemap")
    not_found = Head()
    not_found.feed((site / "404.html").read_text(encoding="utf-8"))
    if "noindex" not in not_found.meta.get("robots", "").lower():
        raise ValueError("Missing route 404 must remain noindex")
