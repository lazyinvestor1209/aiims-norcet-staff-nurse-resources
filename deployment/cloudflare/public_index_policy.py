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
from seo import Head

PRIMARY_ORIGIN = "https://www.justmockai.com"
PUBLIC_ORIGINS = (PRIMARY_ORIGIN, "https://justmockai.com", "https://sarkaripe.pages.dev")
TOP_LEVEL = (
    "/", "/exams", "/about", "/editorial", "/privacy", "/terms", "/contact",
    "/disclaimer", "/study-directory", "/norcet/mock-tests/", "/robots.txt",
    "/sitemap.xml", "/ssc/", "/ssc/mock-tests/", "/railway/", "/railway/mock-tests/",
)
CHAPTER_PATTERNS = ("/nursing/:chapter/", "/ssc/chapters/:chapter/")
PUBLIC_PATTERNS = TOP_LEVEL + CHAPTER_PATTERNS
CHAPTER_ROUTE = re.compile(r"/(?:nursing|ssc/chapters)/[a-z0-9]+(?:-[a-z0-9]+)*/")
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
        "/*", "/source-cache/*", "/study-metrics.json", "/study-home-metrics.json", "/site-catalog.json", "/railway-catalog.json", "/railway-manifest.json",
        *(host + "/source-cache/*" for host in PUBLIC_ORIGINS),
    }
    if set(blocks) != expected | private | {"/_static/*"}:
        raise ValueError("Unexpected header rule outside the reviewed public inventory")
    if blocks["/_static/*"] != ["Cache-Control: public, max-age=31536000, immutable"]:
        raise ValueError("Fingerprint cache rule must only set immutable caching")
    for rule in ("/source-cache/*", "/study-metrics.json", "/study-home-metrics.json", "/site-catalog.json", "/railway-catalog.json", "/railway-manifest.json"):
        if blocks[rule] != ["Cache-Control: no-cache"]:
            raise ValueError("Missing existing cache revalidation rule")
    for host in PUBLIC_ORIGINS:
        if blocks[host + "/source-cache/*"] != ["X-Robots-Tag: noindex"]:
            raise ValueError("Missing explicit raw-source noindex rule")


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
    for prefix in ("nursing", "ssc/chapters"):
        path = site / prefix
        if not path.is_dir():
            raise ValueError("Missing generated chapter namespace: " + prefix)
        actual_chapters.update(p.relative_to(site).as_posix()
                               for p in path.rglob("*") if p.is_file())
    native_manifest=site/'native-nursing-study-routes.json'
    if native_manifest.exists():
        manifest=json.loads(native_manifest.read_text(encoding='utf-8'))
        if manifest.get('schema')!=1 or not isinstance(manifest.get('routes'),dict):
            raise ValueError('Invalid native reader inventory')
        for route,source in manifest['routes'].items():
            if not re.fullmatch(r'/nursing/[a-z0-9-]+/study/[a-z0-9-]+/[a-z0-9-]+-[0-9a-f]{16}/',route) or not isinstance(source,str) or not source.startswith('Chapters/'):
                raise ValueError('Invalid native reader identity')
            path=site/(route.lstrip('/')+'index.html'); head=Head();head.feed(path.read_text(encoding='utf-8'))
            chapter=route.split('/')[2]; guide='/nursing/'+chapter+'/'
            canonical=PRIMARY_ORIGIN+(guide if guide.lstrip('/')+'index.html' in expected_chapters else '/study-directory')
            if head.canonicals!=[canonical] or 'noindex' not in head.meta.get('robots','').lower() or head.meta.get('nursing-native-source')!=source or any(public_rule(host+route) for host in PUBLIC_ORIGINS):
                raise ValueError('Native reader must remain bound and noindex: '+route)
            packaged=path.relative_to(site).as_posix()
            if packaged not in actual_chapters: raise ValueError('Native reader missing from package inventory')
            actual_chapters.remove(packaged)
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
    railway_dir=site/"railway"
    if railway_dir.exists():
        bank=json.loads((site/"railway-catalog.json").read_text(encoding="utf-8"))
        expected={"index.html","mock-tests/index.html"}
        private_entries=set()
        for row in bank["mocks"]:
            match=re.fullmatch(r"rrb-level1-cen09-2025-cbt-mock-(0[1-9]|[1-9][0-9])",row["id"])
            if not match:raise ValueError("Invalid Railway launch identity")
            entry="mock-tests/mock-"+match[1]+"/index.html"
            if entry in expected:raise ValueError("Duplicate Railway launch identity")
            expected.add(entry);private_entries.add(entry)
        actual={p.relative_to(railway_dir).as_posix() for p in railway_dir.rglob("*") if p.is_file()}
        if actual!=expected:raise ValueError("Packaged Railway launch inventory differs from reviewed catalog")
        for entry in sorted(expected):
            path=railway_dir/entry
            head=Head();head.feed(path.read_text(encoding="utf-8"))
            route="/railway/"+entry.removesuffix("index.html")
            private=entry in private_entries
            canonical=PRIMARY_ORIGIN+("/railway/mock-tests/" if private else route)
            if head.canonicals!=[canonical] or ("noindex" in head.meta.get("robots","").lower())!=private or any(bool(public_rule(host+route))==private for host in PUBLIC_ORIGINS):
                raise ValueError("Unexpected Railway native route or indexing: "+entry)
        for asset in ("/railway-catalog.json","/railway-manifest.json"):
            if any(public_rule(host+asset) for host in PUBLIC_ORIGINS):raise ValueError("Railway source JSON must remain noindex")
    robots = (site / "robots.txt").read_text(encoding="utf-8")
    if [line.strip() for line in robots.splitlines() if line.lower().startswith("sitemap:")] != [
            "Sitemap: " + PRIMARY_ORIGIN + "/sitemap.xml"]:
        raise ValueError("robots.txt must name only the www sitemap")
    not_found = Head()
    not_found.feed((site / "404.html").read_text(encoding="utf-8"))
    if "noindex" not in not_found.meta.get("robots", "").lower():
        raise ValueError("Missing route 404 must remain noindex")
